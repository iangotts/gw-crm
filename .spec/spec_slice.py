#!/usr/bin/env python3
"""spec slice: print only the parts of the specs that a step or a set of IDs needs.

Deterministic, stdlib-only. Reading whole specs into an agent's context is the
largest avoidable token cost in spec: every later turn re-reads them. This
prints, from the files named in .spec/config.json:

  * table rows that mention an ID (with that table's header row), and
  * sections whose heading mentions an ID (to the next heading of the same or
    higher level, capped; the cap tells you the line range to Read if needed).

Compact lists and ranges count: "ADR-006, 018", "BR-30 to BR-34", "UI-OPEN-22 to 25".

Usage
  python3 -I .spec/spec_slice.py BR-12 CAP-04 DL-079
  python3 -I .spec/spec_slice.py --step 28a            # plan row + its IDs and sections
  python3 -I .spec/spec_slice.py Tech:6.8 UI:4.2       # sections by number
  python3 -I .spec/spec_slice.py --step 28a --with-decisions
Change-log tables (header "Version ..." or with Date and Change columns) are
skipped unless --include-changelog is given.
Options
  --config PATH   default .spec/config.json      --root DIR  default .
  --max-section-lines N (default 150)            --max-row-chars N (default 2000)
  --plan PATH     default config "plan" or docs/plan.md

The last line reports the size of the slice against the size of the whole
files, so the saving is visible.
"""
import argparse, json, os, re, sys

ID_RX = re.compile(r"(?<![\w-])([A-Z][A-Z]*(?:-[A-Z]+)*)-(\d+)([a-z]?)(?![\w])")
TAIL_RX = re.compile(r"((?:\s*(?:,|\band\b|\bto\b|\.\.|–|—)\s*(?:[A-Z][A-Z]*(?:-[A-Z]+)*-)?\d+[a-z]?(?![\w-]))+)")
HEAD_RX = re.compile(r"^(#{1,6})\s")
REF_RX = re.compile(r"\b(Tech|UI|Business|Biz)(?: Spec)?:? ?(\d+(?:\.\d+)*)\b")
DOC_WORDS = {"tech": ("tech",), "ui": ("ui",), "business": ("biz", "business"), "biz": ("biz", "business")}


def refs_in(text):
    """Section references such as 'Tech 6.8', 'UI 4.2', 'Business 9'."""
    return {(m.group(1).lower(), m.group(2)) for m in REF_RX.finditer(text)}


def section_by_number(text, num, a):
    lines = text.split("\n")
    rx = re.compile(r"^(#{1,6})\s*\**\s*%s(?:\\?\.)?(?:\s|\*)" % re.escape(num).replace("\\.", "\\\\?\\."))
    for i, ln in enumerate(lines):
        h = rx.match(ln)
        if not h:
            continue
        lvl, j = len(h.group(1)), i + 1
        while j < len(lines):
            h2 = HEAD_RX.match(lines[j])
            if h2 and len(h2.group(1)) <= lvl:
                break
            j += 1
        end = min(j, i + a.max_section_lines)
        return ["-- section L%d-%d" % (i + 1, j) + ("" if end == j else " (first %d lines shown; Read the rest if needed)" % a.max_section_lines)] + [clip(x, a.max_row_chars) for x in lines[i:end]]
    return []


def key(prefix, num, suffix=""):
    return (prefix, int(num), suffix)


def ids_in(text):
    """Set of ID keys mentioned in text, expanding compact lists and ranges.
    A list or range item counts only if it has the same digit count as the ID
    it follows ("ADR-006, 018" yes; "BR-12, 2026" no)."""
    out = set()
    for m in ID_RX.finditer(text):
        prefix, num, suf = m.group(1), m.group(2), m.group(3)
        out.add(key(prefix, num, suf))
        t = TAIL_RX.match(text, m.end())
        if not t:
            continue
        prev = int(num)
        for sep, pre, n in re.findall(r"(,|\band\b|\bto\b|\.\.|–|—)\s*((?:[A-Z][A-Z]*(?:-[A-Z]+)*-)?)(\d+)[a-z]?", t.group(1)):
            if pre and pre[:-1] != prefix:
                break
            if not pre and len(n) != len(num):
                break
            v = int(n)
            if sep in ("to", "..", "–", "—") and prev < v and v - prev < 200:
                out.update(key(prefix, x) for x in range(prev, v + 1))
            else:
                out.add(key(prefix, v))
            prev = v
    return out


def parse_id(s):
    m = ID_RX.fullmatch(s.strip())
    if not m:
        raise SystemExit("not an ID: %r (expected like BR-12, DL-079, UI-OPEN-03)" % s)
    return key(m.group(1), m.group(2), m.group(3))


def cells(row):
    parts = re.split(r"(?<!\\)\|", row.strip())
    return [c.strip().strip("*").strip() for c in parts[1:-1]]


def clip(line, n):
    return line if len(line) <= n else line[:n] + " …[row clipped, %d chars]" % len(line)


def slice_file(path, text, want, a, skip_rows=False):
    """Return output lines for one file."""
    lines = text.split("\n")
    out, covered = [], set()
    # sections
    for i, ln in enumerate(lines):
        h = HEAD_RX.match(ln)
        if not h or not (ids_in(ln) & want):
            continue
        lvl, j = len(h.group(1)), i + 1
        while j < len(lines):
            h2 = HEAD_RX.match(lines[j])
            if h2 and len(h2.group(1)) <= lvl:
                break
            j += 1
        end = min(j, i + a.max_section_lines)
        out.append("-- section L%d-%d" % (i + 1, j) + ("" if end == j else " (first %d lines shown; Read the rest if needed)" % a.max_section_lines))
        out += [clip(x, a.max_row_chars) for x in lines[i:end]]
        covered.update(range(i, j))
    # table rows
    if not skip_rows:
        header, last_hdr_out, skip_tbl = None, None, False
        for i, ln in enumerate(lines):
            if not ln.startswith("|"):
                header = None
                continue
            if header is None:
                header = i
                h = [c.lower() for c in cells(ln)]
                skip_tbl = (not a.include_changelog) and bool(h) and (
                    h[0] == "version" or ("change" in h and "date" in h))
            if skip_tbl or i in covered or re.match(r"^\|[\s:|-]+\|\s*$", ln):
                continue
            if i == header:
                if ids_in(ln) & want:  # a table with no header row: its first row is data
                    out.append("-- table at L%d" % (header + 1))
                    out.append("L%d: %s" % (i + 1, clip(ln, a.max_row_chars)))
                    last_hdr_out = header
                continue
            if ids_in(ln) & want:
                if last_hdr_out != header:
                    out.append("-- table at L%d" % (header + 1))
                    out.append(clip(lines[header], a.max_row_chars))
                    last_hdr_out = header
                out.append("L%d: %s" % (i + 1, clip(ln, a.max_row_chars)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--step")
    ap.add_argument("--with-decisions", action="store_true")
    ap.add_argument("--include-changelog", action="store_true",
                    help="also print rows of change-log tables (skipped by default)")
    ap.add_argument("--config", default=".spec/config.json")
    ap.add_argument("--root", default=".")
    ap.add_argument("--plan")
    ap.add_argument("--max-section-lines", type=int, default=150)
    ap.add_argument("--max-row-chars", type=int, default=2000)
    a = ap.parse_args()

    cfg_path = os.path.join(a.root, a.config)
    if not os.path.exists(cfg_path):
        print("config not found: %s" % cfg_path, file=sys.stderr)
        return 2
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    specs = [cfg["authority"]] + [d["path"] for d in cfg.get("dependents", [])]
    dlog = cfg.get("decision_log", "docs/decisions.md")
    plan = a.plan or cfg.get("plan", "docs/plan.md")

    def read(rel):
        p = os.path.join(a.root, rel)
        return open(p, encoding="utf-8").read() if os.path.exists(p) else None

    want, refs = set(), set()
    for x in a.ids:
        r = refs_in(x.replace(":", " "))
        if r and not ID_RX.fullmatch(x.strip()):
            refs |= r
        else:
            want.add(parse_id(x))
    out, mentioned_dl = [], set()

    if a.step:
        ptext = read(plan)
        if ptext is None:
            print("plan not found: %s" % plan, file=sys.stderr)
            return 2
        plines, hdr, found = ptext.split("\n"), None, []
        for i, ln in enumerate(plines):
            if not ln.startswith("|"):
                hdr = None
                continue
            if hdr is None:
                hdr = i
                continue
            c = cells(ln)
            if c and c[0] == a.step and "Step" in cells(plines[hdr])[:1]:
                found.append((hdr, i))
        if not found:
            print("step %s not found in a plan table whose first column is Step" % a.step, file=sys.stderr)
            return 2
        out.append("== %s (step %s)" % (plan, a.step))
        for hdr, i in found:
            out.append(plines[hdr])
            out.append("L%d: %s" % (i + 1, plines[i]))
            head = cells(plines[hdr])
            row = cells(plines[i])
            col = next((k for k, h in enumerate(head) if h.lower().startswith("ids")), None)
            src = row[col] if col is not None and col < len(row) else plines[i]
            step_ids = ids_in(src)
            refs |= refs_in(src)
            mentioned_dl |= {k for k in ids_in(plines[i]) if k[0] == "DL"}
            want |= {k for k in step_ids if k[0] != "DL"}

    if a.with_decisions:
        want |= mentioned_dl

    if not want and not refs and not a.step:
        print("nothing to slice: give IDs or --step", file=sys.stderr)
        return 2
    if not want and not refs:
        out.append("== the step row names no spec IDs or sections; nothing more to print")

    total_whole = 0
    sources = specs + ([dlog] if any(k[0] == "DL" for k in want) else [])
    for rel in sources:
        text = read(rel)
        if text is None:
            continue
        total_whole += len(text)
        part = slice_file(rel, text, want, a)
        if part:
            out.append("== %s" % rel)
            out += part
    for doc, num in sorted(refs):
        words = DOC_WORDS.get(doc, (doc,))
        for rel in specs:
            base = os.path.basename(rel).lower()
            if any(w in re.split(r"[^a-z]+", base) for w in words):
                text = read(rel)
                part = section_by_number(text, num, a) if text else []
                if part:
                    out.append("== %s (%s %s)" % (rel, doc.capitalize(), num))
                    out += part
                break
    if a.step:
        total_whole += len(read(plan) or "")

    left = sorted(mentioned_dl - want)
    if left:
        out.append("== decisions mentioned by the step, not printed (add --with-decisions, or name them):")
        out.append(", ".join("DL-%03d" % k[1] for k in left))

    body = "\n".join(out)
    print(body)
    print("-- slice: ~%d tokens printed; whole files ~%d tokens" % (len(body) // 4, total_whole // 4))
    return 0


if __name__ == "__main__":
    sys.exit(main())
