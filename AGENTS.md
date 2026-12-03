# GW-CRM — agent instructions

This project uses spec (https://github.com/iangotts/spec). Read `.spec/constitution.md` before doing anything.

- Authority: `docs/specs/Business Spec.md`. `docs/specs/Tech Spec.md` and `docs/specs/UI Spec.md` implement it.
- Plan: `docs/plan.md`. Build only steps in an approved plan. Change notes: `docs/plan-changes.md`. Build log (verification results): `docs/build-log.md`, new entries at the end; the plan gets only "Done <date>".
- Decisions: `docs/decisions.md` (append only).
- Reviews: `docs/reviews/` (critique, verify and drift reports).
- Check: `python3 .spec/trace_check.py` must pass before approving specs or starting a build.
- Verify: the commands in `.spec/config.json` `verify.commands`. They need `DATABASE_URL` set to a scratch database, never production.
- Workflow commands: `/spec:spec-critique`, `spec-check`, `spec-plan`, `spec-build`, `spec-verify`, `spec-drift`.
- Stop and ask the human at the gates in the constitution (sections 4 and 8.10).
- Do not edit specs and code in the same step.
- Read by ID, not whole files: `python3 -I .spec/spec_slice.py --step <n>` prints a step's plan row and the spec rows and sections it needs; `spec_slice.py BR-12 DL-007` prints named IDs. Start from the step's Files column.
- One plan step per session: after a step's commit, start a new session (`/clear`). Run the session on the step's tier: `/model sonnet` for Tier M, `/model haiku` for Tier S, the top model for Tier L.
- Show command results, not whole logs: send output to a file and show the summary and failures.
- Code-level detail (interfaces, invariants) lives in the README.md of each folder; the root `README.md` covers running and deploying.
