#!/usr/bin/env python3
"""spec usage report: where a project's Claude Code tokens went, and why.

Stdlib only, read-only on transcripts. Joins three sources:
  * Claude Code transcripts (~/.claude/projects/<project>/*.jsonl): token counts
    per assistant turn, and every tool call and result;
  * .spec/usage/events.jsonl from the plugin hooks: which transcripts belong here;
  * .spec/usage/runs.jsonl from track.py: which skill and step was running.

Splits the work into segments (by run markers, by step commits, or by session)
and reports per segment: turns, output, cache reads and writes, peak context,
models, compactions and the run's outcome. Then the part that explains causes:
CARRY COST. Each tool result stays in context and is re-read on every later
turn until the session ends or compacts, so its cost is about
  tokens(result) x turns it stayed for.
Results are grouped (whole spec reads, plan, decision log, code reads, command
output, search, subagent results...) and the top items listed, with suggestions.

Usage
  python3 -I .spec/usage_report.py                         # markers if any, else sessions
  python3 -I .spec/usage_report.py --by-commit '^step '    # retro: split at step commits
  python3 -I .spec/usage_report.py --since 2026-11-17 --out docs/reviews/usage-2026-12-03.md
  python3 -I .spec/usage_report.py --transcripts ~/.claude/projects/-Users-ian-Projects-piapp
  python3 -I .spec/usage_report.py --snapshot              # also save per-session totals

Estimates: tokens of a tool result are characters / 4. Token counts per turn
are Claude Code's own. The transcript format is not a public contract: unknown
lines are skipped and counted, never fatal.
"""
import argparse, collections, datetime, glob, json, os, re, subprocess, sys

CHARS_PER_TOKEN = 4


# ---------------------------------------------------------------- helpers
def parse_ts(s):
    if not s:
        return None
    try:
        return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


def text_len(content):
    if content is None:
        return 0
    if isinstance(content, str):
        return len(content)
    if isinstance(content, list):
        n = 0
        for b in content:
            if isinstance(b, dict):
                if b.get("type") == "text":
                    n += len(b.get("text", ""))
                elif b.get("type") == "image":
                    n += 6000  # rough: an image costs on the order of 1.5k tokens
                elif "content" in b:
                    n += text_len(b["content"])
                else:
                    n += len(json.dumps(b))
            else:
                n += len(str(b))
        return n
    return len(json.dumps(content))


def fmt(n):
    n = float(n)
    for unit, div in (("B", 1e9), ("M", 1e6), ("k", 1e3)):
        if abs(n) >= div:
            return "%.1f%s" % (n / div, unit)
    return "%d" % n


def pct(a, b):
    return "%d%%" % round(100.0 * a / b) if b else "-"


# ---------------------------------------------------------------- inputs
def load_jsonl(path):
    out = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for ln in f:
                try:
                    out.append(json.loads(ln))
                except Exception:
                    pass
    return out


def default_project_dir(root):
    enc = re.sub(r"[^A-Za-z0-9]", "-", os.path.abspath(root))
    return os.path.join(os.path.expanduser("~"), ".claude", "projects", enc)


def find_transcripts(a, events):
    files = set()
    for d in (a.transcripts or []):
        d = os.path.expanduser(d)
        if os.path.isfile(d):
            files.add(os.path.abspath(d))
        else:
            files.update(os.path.abspath(p) for p in glob.glob(os.path.join(d, "**", "*.jsonl"), recursive=True))
    if not a.transcripts:
        pd = default_project_dir(a.root)
        if os.path.isdir(pd):
            files.update(os.path.abspath(p) for p in glob.glob(os.path.join(pd, "**", "*.jsonl"), recursive=True))
        for e in events:
            for k in ("transcript_path", "agent_transcript_path"):
                p = e.get(k)
                if p and os.path.exists(p):
                    files.add(os.path.abspath(p))
                    sub = os.path.join(os.path.splitext(p)[0], "subagents")
                    if os.path.isdir(sub):
                        files.update(os.path.abspath(x) for x in glob.glob(os.path.join(sub, "*.jsonl")))
    return sorted(files)


class Spec:
    """Classifies file paths against the project's spec files."""

    def __init__(self, root, cfg):
        self.root = os.path.abspath(root)
        self.specs = [cfg.get("authority")] + [d.get("path") for d in cfg.get("dependents", [])]
        self.specs = [s for s in self.specs if s]
        self.plan = cfg.get("plan", "docs/plan.md")
        self.dlog = cfg.get("decision_log", "docs/decisions.md")
        self.blog = cfg.get("build_log", "docs/build-log.md")

    def rel(self, p):
        if not p:
            return ""
        try:
            r = os.path.relpath(os.path.abspath(p), self.root)
            return p if r.startswith("..") else r
        except Exception:
            return p

    def kind(self, path):
        r = self.rel(path)
        if r in self.specs:
            return "spec (whole file read)"
        if r == self.plan:
            return "plan.md read"
        if r == self.dlog:
            return "decision log read"
        if r == self.blog or r == "docs/plan-changes.md":
            return "build log / plan changes read"
        if r.startswith("docs/reviews/"):
            return "review report read"
        if r.startswith(".spec/") or r.endswith("AGENTS.md") or r.endswith("CLAUDE.md"):
            return "harness files read"
        if r.endswith(".md"):
            return "other docs read"
        return "code / other file read"


def classify(name, inp, spec):
    inp = inp or {}
    if name == "Read":
        p = inp.get("file_path", "")
        k = spec.kind(p)
        if k == "spec (whole file read)" and (inp.get("limit") or inp.get("offset")):
            k = "spec (part read)"
        return k, spec.rel(p)
    if name == "Bash":
        c = inp.get("command", "")
        if "spec_slice" in c:
            return "spec slice", c[:80]
        if "trace_check" in c:
            return "trace check output", c[:80]
        if re.search(r"\b(test|pytest|jest|vitest|xcodebuild|pnpm|npm|swift|tsc|lint)\b", c):
            return "test / build output", c[:80]
        return "other command output", c[:80]
    if name in ("Grep", "Glob"):
        return "search results", (inp.get("pattern") or "")[:80]
    if name in ("Task", "Agent"):
        return "subagent result", (inp.get("subagent_type") or inp.get("description") or "")[:80]
    if name in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        return "edit / write echo", spec.rel(inp.get("file_path", ""))
    if name in ("WebFetch", "WebSearch"):
        return "web", (inp.get("url") or inp.get("query") or "")[:80]
    if name == "Skill":
        return "skill instructions", inp.get("skill", "")
    if name.startswith("mcp__"):
        return "MCP tool result", name
    return "other tool result", name


# ---------------------------------------------------------------- parsing
class Turn:
    __slots__ = ("ts", "model", "usage", "session", "sidechain", "file", "seg")


def parse_transcript(path, spec, stats):
    """Returns (turns, items). items: dicts with tokens, kind, label, carry, ts, session."""
    entries = load_jsonl(path)
    in_subdir = os.sep + "subagents" + os.sep in path
    turns, items = [], []
    seen_msg = {}
    tool_meta = {}  # tool_use_id -> (kind, label)
    live = []  # [item, turn_index_added] on the main stream
    t = 0  # assistant turns on the main stream so far

    def flush():
        for it, t0 in live:
            it["carry"] += it["tokens"] * (t - t0)
        live.clear()

    for e in entries:
        etype = e.get("type")
        side = bool(e.get("isSidechain")) and not in_subdir
        if e.get("isCompactSummary") or (etype == "system" and e.get("subtype") == "compact_boundary"):
            if not side:
                flush()
                stats["compactions"].append((parse_ts(e.get("timestamp")), e.get("sessionId")))
            continue
        msg = e.get("message") if isinstance(e.get("message"), dict) else None
        if etype == "assistant" and msg:
            mid = msg.get("id") or e.get("uuid")
            content = msg.get("content") if isinstance(msg.get("content"), list) else []
            for b in content:
                if isinstance(b, dict) and b.get("type") == "tool_use":
                    tool_meta[b.get("id")] = classify(b.get("name", ""), b.get("input"), spec)
            if mid in seen_msg:
                seen_msg[mid].usage = msg.get("usage") or seen_msg[mid].usage
                continue
            tr = Turn()
            tr.ts, tr.model, tr.usage = parse_ts(e.get("timestamp")), msg.get("model"), msg.get("usage") or {}
            tr.session, tr.sidechain, tr.file, tr.seg = e.get("sessionId"), side or in_subdir, path, None
            seen_msg[mid] = tr
            turns.append(tr)
            if not side:
                t += 1
                out_chars = sum(text_len([b]) for b in content if isinstance(b, dict) and b.get("type") in ("text", "tool_use"))
                if out_chars:
                    it = {"tokens": out_chars / CHARS_PER_TOKEN, "kind": "assistant's own text and tool calls",
                          "label": "", "carry": 0.0, "ts": tr.ts, "session": tr.session, "file": path}
                    items.append(it)
                    live.append((it, t))
        elif etype == "user" and msg and not side:
            content = msg.get("content")
            if isinstance(content, list):
                for b in content:
                    if isinstance(b, dict) and b.get("type") == "tool_result":
                        kind, label = tool_meta.get(b.get("tool_use_id"), ("other tool result", ""))
                        n = text_len(b.get("content"))
                        it = {"tokens": n / CHARS_PER_TOKEN, "kind": kind, "label": label, "carry": 0.0,
                              "ts": parse_ts(e.get("timestamp")), "session": e.get("sessionId"), "file": path}
                        items.append(it)
                        live.append((it, t))
                    elif isinstance(b, dict) and b.get("type") == "text":
                        it = {"tokens": len(b.get("text", "")) / CHARS_PER_TOKEN, "kind": "prompts and injected text",
                              "label": "", "carry": 0.0, "ts": parse_ts(e.get("timestamp")),
                              "session": e.get("sessionId"), "file": path}
                        items.append(it)
                        live.append((it, t))
            elif isinstance(content, str):
                it = {"tokens": len(content) / CHARS_PER_TOKEN, "kind": "prompts and injected text", "label": "",
                      "carry": 0.0, "ts": parse_ts(e.get("timestamp")), "session": e.get("sessionId"), "file": path}
                items.append(it)
                live.append((it, t))
        elif etype in ("assistant", "user"):
            stats["skipped"] += 1
    flush()
    return turns, items


# ---------------------------------------------------------------- segments
def segments_from_runs(runs):
    segs, open_ = [], {}
    for r in sorted(runs, key=lambda r: r.get("ts", "")):
        k = (r.get("skill"), r.get("step"))
        if r.get("event") == "start":
            s = {"label": "%s%s" % (r.get("skill"), " step %s" % r["step"] if r.get("step") else ""),
                 "start": parse_ts(r.get("ts")), "end": None, "outcome": None, "attempts": None,
                 "findings": None, "accepted": None, "ids": r.get("ids"), "tier": r.get("tier")}
            segs.append(s)
            open_[k] = s
        elif r.get("event") == "end" and k in open_:
            s = open_.pop(k)
            s["end"] = parse_ts(r.get("ts"))
            for f in ("outcome", "attempts", "findings", "accepted"):
                s[f] = r.get(f)
    for s in segs:
        if s["end"] is None:
            s["outcome"] = s["outcome"] or "no end marker"
    return segs


def segments_from_commits(root, pattern):
    try:
        out = subprocess.run(["git", "-C", root, "log", "--reverse", "--format=%cI%x09%s"],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return []
    rx, segs, prev = re.compile(pattern), [], None
    for ln in out.splitlines():
        if "\t" not in ln:
            continue
        ts, subj = ln.split("\t", 1)
        if rx.search(subj):
            end = parse_ts(ts)
            segs.append({"label": subj[:70], "start": prev, "end": end, "outcome": "committed"})
            prev = end
    if segs:
        segs.append({"label": "(after last matching commit)", "start": prev, "end": None, "outcome": None})
    return segs


def assign(ts, segs):
    """Latest segment whose window holds ts."""
    best = None
    for i, s in enumerate(segs):
        st, en = s.get("start"), s.get("end")
        if ts is None:
            continue
        if (st is None or ts >= st) and (en is None or ts <= en):
            if best is None or (st and (segs[best].get("start") is None or st >= segs[best]["start"])):
                best = i
    return best


# ---------------------------------------------------------------- report
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--config", default=".spec/config.json")
    ap.add_argument("--transcripts", action="append", help="transcript file or folder (repeatable)")
    ap.add_argument("--since", help="ignore turns before this date (YYYY-MM-DD)")
    ap.add_argument("--by-commit", metavar="REGEX", help="split at commits whose subject matches")
    ap.add_argument("--by-session", action="store_true")
    ap.add_argument("--top", type=int, default=15)
    ap.add_argument("--out")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--snapshot", action="store_true", help="save per-session totals to .spec/usage/sessions/")
    a = ap.parse_args()

    cfg_path = os.path.join(a.root, a.config)
    cfg = json.load(open(cfg_path, encoding="utf-8")) if os.path.exists(cfg_path) else {}
    spec = Spec(a.root, cfg)
    udir = os.path.join(a.root, ".spec", "usage")
    events = load_jsonl(os.path.join(udir, "events.jsonl"))
    runs = load_jsonl(os.path.join(udir, "runs.jsonl"))
    since = parse_ts(a.since + "T00:00:00+00:00") if a.since else None

    files = find_transcripts(a, events)
    if not files:
        print("no transcripts found. Looked in %s and .spec/usage/events.jsonl; pass --transcripts DIR."
              % default_project_dir(a.root), file=sys.stderr)
        return 2

    stats = {"compactions": [], "skipped": 0}
    turns, items = [], []
    for f in files:
        tt, ii = parse_transcript(f, spec, stats)
        turns += tt
        items += ii
    if since:
        turns = [t for t in turns if t.ts and t.ts >= since]
        items = [i for i in items if i["ts"] and i["ts"] >= since]
    if not turns:
        print("no assistant turns in range", file=sys.stderr)
        return 2

    # segments
    if a.by_commit:
        segs, mode = segments_from_commits(a.root, a.by_commit), "step commits matching %r" % a.by_commit
    elif runs and not a.by_session:
        segs, mode = segments_from_runs(runs), "run markers (.spec/usage/runs.jsonl)"
    else:
        segs, mode = [], "sessions"
    if not segs:
        sess = collections.OrderedDict()
        for t in sorted(turns, key=lambda t: t.ts or datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)):
            if t.sidechain and t.session in sess:
                continue
            sess.setdefault(t.session, [t.ts, t.ts])
            sess[t.session][1] = t.ts
        segs = [{"label": "session %s" % (k or "?")[:8], "start": v[0], "end": v[1], "outcome": None,
                 "session": k} for k, v in sess.items()]
        mode = "sessions"
    by_sid = {s["session"]: i for i, s in enumerate(segs)} if mode == "sessions" else None

    def seg_index(ts, sid):
        if by_sid is not None:
            return by_sid.get(sid)
        return assign(ts, segs)
    unmarked = {"label": "(no segment)", "start": None, "end": None, "outcome": None}

    agg = collections.defaultdict(lambda: {"turns": 0, "sub_turns": 0, "out": 0, "cr": 0, "cw": 0, "inp": 0,
                                           "peak": 0, "models": collections.Counter(), "sessions": set(),
                                           "compactions": 0, "carry": collections.Counter()})
    seg_of_session = collections.defaultdict(set)
    for t in turns:
        i = seg_index(t.ts, t.session)
        s = segs[i] if i is not None else unmarked
        g = agg[s["label"]]
        u = t.usage
        g["turns"] += 1
        g["sub_turns"] += 1 if t.sidechain else 0
        g["out"] += u.get("output_tokens", 0) or 0
        g["cr"] += u.get("cache_read_input_tokens", 0) or 0
        g["cw"] += u.get("cache_creation_input_tokens", 0) or 0
        g["inp"] += u.get("input_tokens", 0) or 0
        ctx = sum((u.get(k, 0) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        if not t.sidechain:
            g["peak"] = max(g["peak"], ctx)
            seg_of_session[t.session].add(s["label"])
        if t.model:
            g["models"][t.model.replace("claude-", "")] += 1
        g["sessions"].add(t.session)
    for ts, sid in stats["compactions"]:
        if since and ts and ts < since:
            continue
        i = seg_index(ts, sid)
        agg[(segs[i] if i is not None else unmarked)["label"]]["compactions"] += 1
    by_kind, by_item = collections.Counter(), collections.Counter()
    reads = collections.Counter()
    for it in items:
        i = seg_index(it["ts"], it["session"])
        lbl = (segs[i] if i is not None else unmarked)["label"]
        agg[lbl]["carry"][it["kind"]] += it["carry"]
        by_kind[it["kind"]] += it["carry"]
        if it["label"]:
            by_item[(it["kind"], it["label"])] += it["carry"]
        if it["kind"].endswith("read") or it["kind"].startswith("spec ("):
            reads[(it["session"], it["label"])] += 1

    tot = {k: sum(g[k] for g in agg.values()) for k in ("turns", "sub_turns", "out", "cr", "cw", "inp")}
    total_carry = sum(by_kind.values())
    # fixed overhead: the smallest main-stream context per session approximates system prompt + tools
    fixed = 0
    per_sess_min = {}
    for t in turns:
        if t.sidechain:
            continue
        u = t.usage
        c = sum((u.get(k, 0) or 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        if c:
            per_sess_min[t.session] = min(per_sess_min.get(t.session, c), c)
    for t in turns:
        if not t.sidechain:
            fixed += per_sess_min.get(t.session, 0)

    multi = {s: sorted(v) for s, v in seg_of_session.items() if len(v - {"(no segment)"}) > 1}
    repeats = sorted(((n, s, p) for (s, p), n in reads.items() if n >= 3), reverse=True)[:10]

    # suggestions
    sugg = []

    def share(*kinds):
        return sum(by_kind[k] for k in kinds) / total_carry if total_carry else 0

    if share("spec (whole file read)") > 0.10:
        sugg.append("Whole spec reads are %s of carry cost. Use `spec_slice.py <IDs>` or `--step N` instead of reading specs whole." % pct(share("spec (whole file read)"), 1))
    if share("plan.md read", "decision log read") > 0.10:
        sugg.append("plan.md and the decision log are %s of carry cost. Slice the step row (`spec_slice.py --step N`) and name only the DL entries needed; move old plan change notes out of plan.md." % pct(share("plan.md read", "decision log read"), 1))
    if share("test / build output", "other command output") > 0.15:
        sugg.append("Command output is %s of carry cost. Send verification output to a file and show the summary and failures only." % pct(share("test / build output", "other command output"), 1))
    if share("code / other file read", "search results") > 0.30:
        sugg.append("Code reads and searches are %s of carry cost. Name the files per step in the plan's Files column, and read ranges, not whole files." % pct(share("code / other file read", "search results"), 1))
    if multi and mode != "sessions":
        sugg.append("%d session(s) ran more than one segment. One step per session stops context carrying over (end the step, then /clear)." % len(multi))
    comp = sum(g["compactions"] for g in agg.values())
    if comp:
        sugg.append("%d compaction(s): those steps outgrew the context window. Split them in the plan." % comp)
    heavy = []
    for s in segs:
        g = agg.get(s["label"])
        if not g or s.get("tier") not in ("S", "M") or not g["turns"]:
            continue
        main = sum(n for m, n in g["models"].items() if "opus" in m or "fable" in m or "mythos" in m)
        if main / g["turns"] > 0.5:
            heavy.append(s["label"])
    if heavy:
        sugg.append("%d Tier S/M segment(s) ran mostly on a top-tier model (%s). Run those on the tier's model (`/model sonnet` for M); it is faster and cheaper." % (len(heavy), ", ".join(heavy[:5])))
    if repeats:
        sugg.append("%d file(s) were read 3 or more times in one session (see Repeat reads)." % len(repeats))
    if fixed and tot["cr"] and fixed / max(tot["cr"], 1) > 0.25:
        sugg.append("Fixed overhead (system prompt, tools, CLAUDE.md, MCP tool lists) is about %s of cache reads. Trim always-loaded instructions and unused MCP servers." % pct(fixed, tot["cr"]))

    if a.snapshot:
        sd = os.path.join(udir, "sessions")
        os.makedirs(sd, exist_ok=True)
        gi = os.path.join(udir, ".gitignore")
        if not os.path.exists(gi):
            open(gi, "w").write("*\n")
        per = collections.defaultdict(lambda: collections.Counter())
        for t in turns:
            c = per[t.session]
            c["turns"] += 1
            for k in ("output_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "input_tokens"):
                c[k] += t.usage.get(k, 0) or 0
            c["first"] = c["first"] or (t.ts.isoformat() if t.ts else "")
        for sid, c in per.items():
            with open(os.path.join(sd, "%s.json" % (sid or "unknown")), "w") as f:
                json.dump(dict(c), f, indent=1)

    if a.json:
        print(json.dumps({"mode": mode, "totals": tot, "carry_by_kind": by_kind, "fixed_overhead": fixed,
                          "segments": {k: {**{x: v[x] for x in ("turns", "sub_turns", "out", "cr", "cw", "inp", "peak", "compactions")},
                                           "models": dict(v["models"]), "carry": dict(v["carry"])} for k, v in agg.items()},
                          "suggestions": sugg, "skipped_lines": stats["skipped"]}, indent=1, default=str))
        return 0

    L = []
    w = L.append
    first = min((t.ts for t in turns if t.ts), default=None)
    last = max((t.ts for t in turns if t.ts), default=None)
    w("# spec usage report")
    w("")
    w("Project: %s · %d transcript file(s) · %s to %s · split by %s" % (
        cfg.get("project", os.path.basename(os.path.abspath(a.root))), len(files),
        first.date() if first else "?", last.date() if last else "?", mode))
    w("")
    w("## Totals")
    w("| Turns (subagent) | Output | Cache written | Cache read | Uncached input | Est. fixed overhead |")
    w("|---|---|---|---|---|---|")
    w("| %d (%d) | %s | %s | %s | %s | %s (%s of cache reads) |" % (
        tot["turns"], tot["sub_turns"], fmt(tot["out"]), fmt(tot["cw"]), fmt(tot["cr"]), fmt(tot["inp"]),
        fmt(fixed), pct(fixed, tot["cr"])))
    w("")
    w("## Suggestions")
    w("\n".join("- " + s for s in sugg) if sugg else "- Nothing stands out above the thresholds.")
    w("")
    w("## Carry cost by kind")
    w("Estimated tokens re-read because each item stayed in context. Ranks causes; not exact billing.")
    w("")
    w("| Kind | Carry | Share |")
    w("|---|---|---|")
    for k, v in by_kind.most_common():
        if v >= 1:
            w("| %s | %s | %s |" % (k, fmt(v), pct(v, total_carry)))
    w("")
    w("## Top items by carry cost")
    w("| # | Kind | Item | Carry |")
    w("|---|---|---|---|")
    for n, ((k, lbl), v) in enumerate(by_item.most_common(a.top), 1):
        w("| %d | %s | `%s` | %s |" % (n, k, lbl.replace("|", "\\|").replace("`", "'")[:80], fmt(v)))
    w("")
    w("## Segments")
    w("| Segment | Outcome | Turns (sub) | Output | Cache read | Cache written | Peak context | Compactions | Top carry | Models |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    order = [s["label"] for s in segs] + [unmarked["label"]]
    seen = set()
    meta = {s["label"]: s for s in segs}
    for lbl in order:
        if lbl in seen or lbl not in agg or not (agg[lbl]["turns"] or sum(agg[lbl]["carry"].values()) >= 1):
            continue
        seen.add(lbl)
        g, m = agg[lbl], meta.get(lbl, {})
        oc = m.get("outcome") or ""
        if m.get("attempts"):
            oc += " (%s attempts)" % m["attempts"]
        if m.get("findings"):
            oc += " findings %s" % m["findings"] + (", %s accepted" % m["accepted"] if m.get("accepted") is not None else "")
        topk = g["carry"].most_common(1)
        w("| %s | %s | %d (%d) | %s | %s | %s | %s | %d | %s | %s |" % (
            lbl.replace("|", "/"), oc, g["turns"], g["sub_turns"], fmt(g["out"]), fmt(g["cr"]), fmt(g["cw"]),
            fmt(g["peak"]), g["compactions"], ("%s %s" % (topk[0][0], fmt(topk[0][1]))) if topk else "",
            ", ".join("%s %d" % (k, v) for k, v in g["models"].most_common(3))))
    w("")
    if repeats:
        w("## Repeat reads (3+ times in one session)")
        w("| Times | Session | File |")
        w("|---|---|---|")
        for n, s, p in repeats:
            w("| %d | %s | `%s` |" % (n, (s or "?")[:8], p))
        w("")
    if multi and mode != "sessions":
        w("## Sessions that ran more than one segment")
        for s, v in list(multi.items())[:10]:
            w("- %s: %s" % ((s or "?")[:8], "; ".join(v)[:300]))
        w("")
    w("## Notes")
    w("- Carry uses characters / %d for tokens and assumes an item stays in context until the session ends or compacts." % CHARS_PER_TOKEN)
    w("- Fixed overhead is the smallest context seen in each session, times that session's turns.")
    w("- Subagent results are counted once in the main session; subagents' own turns are in the token totals.")
    if stats["skipped"]:
        w("- %d transcript line(s) had an unexpected shape and were skipped." % stats["skipped"])
    report = "\n".join(L) + "\n"
    if a.out:
        os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
        open(a.out, "w", encoding="utf-8").write(report)
        print("wrote %s" % a.out)
        print("\n".join(L[:20]))
    else:
        print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
