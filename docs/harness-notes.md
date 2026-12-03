# Harness notes

What the spec harness got wrong or lacked on this project. Take these back to `iangotts/spec` as v0.2 changes.

| Date | Note | Suggested change |
|---|---|---|
| 3 Dec 2026 | There is no path for adopting a project whose code is ahead of its specs. `docs/USAGE.md` covers "existing project with specs" and "no specs", but GW-CRM had design documents without IDs and no Business Spec | Add a "brownfield" route to `spec-init`: rebuild the Business Spec from source documents and decisions, mark as-built choices "[as built, confirm]" with a gap each, then run `spec-drift` |
| 3 Dec 2026 | `init.sh` created template Tech and UI specs where design documents already existed under another path; they had to be replaced by moving the old files over them | Ask for existing spec paths before copying templates, and skip those templates |
| 3 Dec 2026 | `trace_check.py` does not read `docs/plan.md`, so "every BR in a step or Not planned" is checked by the reviewer only | Optional plan coverage check: every authority BR appears in the plan |
| 3 Dec 2026 | The `spec-reviewer` agent is only available when the plugin is installed. In a cloud session without it, reviews ran in general-purpose agents given the reviewer's text | Note the fallback in `spec-critique`, or ship the reviewer prompt as a file the skill can pass |
| 3 Dec 2026 | Verification commands that need a database (`DATABASE_URL`) have nowhere to say so in `config.json` | Add `verify.needs` (used here) to the template |
| 3 Dec 2026 | Coverage counts a mention anywhere, so a "None" or "Not built" traceability row passes. Known limit in `docs/DESIGN.md`; it matters more on brownfield projects where many IDs are unbuilt | v0.2 section-level mapping check, or flag rows whose "Where implemented" says "Not built" in a summary |
