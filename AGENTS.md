# GW-CRM — agent instructions

This project uses spec (https://github.com/iangotts/spec). Read `.spec/constitution.md` before doing anything.

- Authority: `docs/specs/Business Spec.md`. `docs/specs/Tech Spec.md` and `docs/specs/UI Spec.md` implement it.
- Plan: `docs/plan.md`. Build only steps in an approved plan.
- Decisions: `docs/decisions.md` (append only).
- Reviews: `docs/reviews/` (critique, verify and drift reports).
- Check: `python3 .spec/trace_check.py` must pass before approving specs or starting a build.
- Verify: the commands in `.spec/config.json` `verify.commands`. They need `DATABASE_URL` set to a scratch database, never production.
- Workflow commands: `/spec:spec-critique`, `spec-check`, `spec-plan`, `spec-build`, `spec-verify`, `spec-drift`.
- Stop and ask the human at the gates in the constitution (sections 4 and 8.10).
- Do not edit specs and code in the same step.
- Code-level detail (interfaces, invariants) lives in the README.md of each folder; the root `README.md` covers running and deploying.
