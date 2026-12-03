# GW-CRM build plan: change notes

Moved out of `docs/plan.md` on 3 Dec 2026 (DL-023). Oldest first, as before.

| Version | Date | Change |
|---|---|---|
| 10 Nov 2026 | 10 Nov 2026 | Phases 1 to 9 done; phase 10 (cutover) started. Was `docs/designs/build-plan.md` |
| 3 Dec 2026 | 3 Dec 2026 | Moved to `docs/plan.md` in the spec plan format. Remaining work split into steps tied to Business Spec IDs. Phases 1 to 9 kept below as history. Import rules moved to the Business Spec (BR-46 to BR-50) |
| 3 Dec 2026 (b) | 3 Dec 2026 | Fixes from the plan review: named gated actions in step 9; spec-first sub-steps in 4, 7, 8; step 10 depends on 9; plan approval in step 0; 22 memberships sourced; UI-OPEN-02 placed. Defects found in review added as steps A1 to A8 |
| 3 Dec 2026 (c) | 3 Dec 2026 | Ian's answers (DL-015 to DL-020): step 7 is the Users page and self-service reset; step 8 builds the agent role; new steps A9 (client name out of calendar events), A10 (paid date any date), 15 (per-contact tracking) and 16 (pipeline revision, waiting for Ian's list) |
| 3 Dec 2026 (d) | 3 Dec 2026 | Fixes from the second review (`docs/reviews/ui-spec-v1.2-and-plan-c-2026-12-03.md`) and Ian's acceptance of its defaults (DL-021): production deploy gate PD named and used by every migration step; new steps A11 to A16 for defects found in review; step 9 waits for every A step; step 13 waits for step 7 and names each gated command; spec-first text in 7, 8 and A6; A9 now changes the event title; repeat restore moved to step 14; step 16 moved to Not planned until Ian's list arrives; closed gaps listed |
| 3 Dec 2026 (e) | 3 Dec 2026 | Fixes from the third review (`docs/reviews/ui-spec-v1.3-and-plan-d-2026-12-03.md`) and Ian's acceptance of its defaults (DL-022): PD covers staging and production; exact undo for disabling a login; seed target and undo; system sender in step 9; step 7 covers BR-02 and BR-05, the SECURITY DEFINER functions and its route to production; step 8 extends `create-user` and the agent refusals; A2 refuses a zero deposit; A12 covers form, consent, export and send; go-live without steps 4 and 15 recorded |
| 3 Dec 2026 (f) | 3 Dec 2026 | spec v0.3 conventions (DL-023): Files column added to the steps; this change log moved here; build log in `docs/build-log.md`. No step's goal, IDs, dependencies, verification or tier changed |
