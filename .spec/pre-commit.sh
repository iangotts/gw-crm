#!/usr/bin/env bash
# spec pre-commit: deterministic checks before every commit, so the agent
# doesn't spend turns running them and a failing check can't slip through.
#
# Installed by: init.sh --pre-commit   (copies this to .spec/pre-commit.sh and
# adds a one-line .git/hooks/pre-commit that runs it).
#   * trace_check.py, when a staged file is a spec, the plan, the decision log
#     or .spec/config.json;
#   * each command in config "verify.precommit" (keep these fast: lint, unit tests).
# Prints one line on success, and only the tail of a failing check.
# Skip once, for an emergency: git commit --no-verify
set -u
top="$(git rev-parse --show-toplevel 2>/dev/null)" || exit 0
cd "$top" || exit 0
[ -f .spec/config.json ] || exit 0
staged="$(git diff --cached --name-only --diff-filter=ACMRD)"
[ -n "$staged" ] || exit 0

cfg="$(python3 -I - <<'PY'
import json
c = json.load(open(".spec/config.json", encoding="utf-8"))
paths = [c.get("authority")] + [d.get("path") for d in c.get("dependents", [])]
paths += [c.get("decision_log", "docs/decisions.md"), c.get("plan", "docs/plan.md"), ".spec/config.json"]
for p in paths:
    if p:
        print("P\t" + p)
for cmd in (c.get("verify") or {}).get("precommit", []) or []:
    print("C\t" + cmd)
PY
)" || { echo "spec pre-commit: could not read .spec/config.json; skipping checks"; exit 0; }

log="$(mktemp)"; trap 'rm -f "$log"' EXIT
ran=""
spec_changed=0
while IFS=$'\t' read -r kind val; do
  [ "$kind" = P ] || continue
  if printf '%s\n' "$staged" | grep -Fxq -- "$val"; then spec_changed=1; fi
done <<< "$cfg"

if [ "$spec_changed" = 1 ] && [ -f .spec/trace_check.py ]; then
  if ! python3 -I .spec/trace_check.py > "$log" 2>&1; then
    echo "spec pre-commit: trace check FAILED (commit blocked)"; tail -n 30 "$log"
    echo "Fix the specs, or skip once with: git commit --no-verify"; exit 1
  fi
  ran="trace check"
fi

while IFS=$'\t' read -r kind val; do
  [ "$kind" = C ] || continue
  if ! bash -c "$val" > "$log" 2>&1; then
    echo "spec pre-commit: '$val' FAILED (commit blocked)"; tail -n 40 "$log"
    echo "Skip once with: git commit --no-verify"; exit 1
  fi
  ran="${ran:+$ran, }$val"
done <<< "$cfg"

[ -n "$ran" ] && echo "spec pre-commit: passed ($ran)"
exit 0
