#!/usr/bin/env python3
"""spec run markers: record which skill and step was running, and how it ended.

Stdlib only. Writes one JSON line per call to .spec/usage/runs.jsonl. The
folder ignores itself (.spec/usage/.gitignore holds "*"), so markers never
dirty the working tree. usage_report.py joins these markers to the token
counts Claude Code already keeps in its transcripts.

Usage
  python3 -I .spec/track.py start spec-build --step 7 --ids BR-12,CAP-04
  python3 -I .spec/track.py end   spec-build --step 7 --outcome pass --attempts 1
  python3 -I .spec/track.py end   spec-critique --outcome done --findings 0/2/5 --accepted 4

Outcomes are free text; use pass, fail, stopped (human gate or spec gap), done.
--findings is blocker/major/minor counts from a review; --accepted how many the
human accepted. Never fails the caller: errors print one line and exit 0.
"""
import argparse, datetime, json, os, subprocess, sys

HARNESS_VERSION = "0.3.0"


def ensure_dir(root):
    d = os.path.join(root, ".spec", "usage")
    os.makedirs(d, exist_ok=True)
    gi = os.path.join(d, ".gitignore")
    if not os.path.exists(gi):
        with open(gi, "w") as f:
            f.write("# local usage data for spec; not committed\n*\n")
    return d


def git_head(root):
    try:
        return subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"],
                              capture_output=True, text=True, timeout=5).stdout.strip() or None
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("event", choices=["start", "end", "note"])
    ap.add_argument("skill")
    ap.add_argument("--step")
    ap.add_argument("--ids")
    ap.add_argument("--tier", help="the plan step's model tier: S, M or L")
    ap.add_argument("--outcome")
    ap.add_argument("--attempts", type=int)
    ap.add_argument("--findings", help="blocker/major/minor, e.g. 0/2/5")
    ap.add_argument("--accepted", type=int)
    ap.add_argument("--note")
    ap.add_argument("--root", default=".")
    a = ap.parse_args()
    try:
        d = ensure_dir(a.root)
        rec = {
            "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
            "event": a.event, "skill": a.skill, "step": a.step,
            "ids": [x.strip() for x in a.ids.split(",")] if a.ids else None, "tier": a.tier,
            "outcome": a.outcome, "attempts": a.attempts,
            "findings": a.findings, "accepted": a.accepted, "note": a.note,
            "head": git_head(a.root), "harness": HARNESS_VERSION,
        }
        rec = {k: v for k, v in rec.items() if v is not None}
        with open(os.path.join(d, "runs.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        print("tracked: %s %s%s" % (a.event, a.skill, " step %s" % a.step if a.step else ""))
    except Exception as e:  # tracking must never block the work
        print("track: not recorded (%s)" % e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
