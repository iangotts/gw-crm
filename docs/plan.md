# GW-CRM — Build Plan

Status: Draft   ·   Owner: Ian   ·   Implements: Business Spec v0.1, Tech Spec v1.0, UI Spec v1.0

`spec-build` may start only after Ian approves the three specs and this plan (constitution 4.1, 6.1). Steps marked **HUMAN GATE** stop and ask before the action, with the exact action and how to undo it.

## Change log
| Version | Date | Change |
|---|---|---|
| 10 Nov 2026 | 10 Nov 2026 | Phases 1 to 9 done; phase 10 (cutover) started. Was `docs/designs/build-plan.md` |
| 3 Dec 2026 | 3 Dec 2026 | Moved to `docs/plan.md` in the spec plan format. Remaining work split into steps tied to Business Spec IDs. Phases 1 to 9 kept below as history. Import rules moved to the Business Spec (BR-46 to BR-50) |

## Done before the spec workflow (phases 1 to 9)

Built and tested before 3 Dec 2026 without stable IDs. Step 0 checks them against the IDs.

| # | Phase | Covers |
|---|---|---|
| 1 | Schema and tenancy | BR-01, BR-03 (database side) |
| 2 | Backend and login | CAP-01, BR-02, BR-05 |
| 3 | Core screens (venues on hold, DL-013) | CAP-04 to CAP-10, BR-07 to BR-22 |
| 4 | UTM links | CAP-11, BR-23 to BR-26 |
| 5 | Subscribe, unsubscribe, marketing export | CAP-13 to CAP-15, BR-32 to BR-36 |
| 6 | One-to-one email on SendGrid | CAP-12, BR-27 to BR-31 |
| 7 | Google Calendar link | CAP-16, BR-37 to BR-39 |
| 8 | Gig to money | CAP-17, CAP-18, BR-40 to BR-45 |
| 9 | Import from GW-GIG | CAP-19, BR-46 to BR-51 |
| 10 | Cutover: started (Dockerfile, `railway.json`, migrator without psql). Not deployed | CAP-23 (part) |

Branches: `phase-1-schema` is the repo's default branch and carries all the work.

## Steps

| Step | Goal | IDs satisfied | Depends on | Verification | Reversible? | Tier |
|---|---|---|---|---|---|---|
| 0 | Ian answers the open gaps that block steps (G-04, G-11, G-13, G-14 at least), then approves the three specs | All | None | Specs show `Status: Approved`; `python3 .spec/trace_check.py` prints PASS | Yes | HUMAN GATE |
| 1 | Baseline verify of what phases 1 to 9 built, per ID | BR-01 to BR-45, BR-47 to BR-49, BR-51 | 0 | `spec-verify` on those IDs; the five `verify.commands` pass; manual check list for screen-only rules (archive confirm, Do not email chip, read-only controls, phone layout) | Yes (report only) | L |
| 2 | Import checks the 82 gigs and 22 memberships | BR-46, T-03 | 0 | New expected counts in `src/cli/import.ts:EXPECTED`; a unit test that a wrong gig count prints DIFF | Yes | S |
| 3 | Test the import command's `--dry-run` and `--yes` guards | BR-50, T-07 | 0 | Test: dry run leaves the database unchanged; load without `--yes` exits non-zero and writes nothing | Yes | S |
| 4 | Add, edit and remove contact roles from the contact drawer | BR-16, T-06, UI-OPEN-01 | 0 | API tests for role create, edit, delete, another band refused, read-only refused; manual check in the drawer | Yes (new routes, no migration) | M |
| 5 | Browser smoke tests: login, band switch, move a gig, plan deposit and balance, read-only sees no edit controls, phone width 390px | BR-03, BR-07, BR-10, BR-17, BR-41, T-01 | 0 | `npx playwright test` passes locally against a scratch database; added to `verify.commands` | Yes | M |
| 6 | Backups: turn on Railway automated Postgres backups and restore one into a scratch database | BR-54, T-09 | 9 | Written record in `docs/reviews/` of the restore: date, size, app starts on the copy, row counts match | Backup: yes. Spend: HUMAN GATE | HUMAN GATE |
| 7 | Password reset and invite screens, per G-11 | CAP-02, CAP-03, BR-06, T-05, T-10 | 0 (G-11 answered) | API tests: reset token single use and expiring, 12-character rule, another band refused; manual check of both screens. If G-11 says admin-set only, this step becomes "Not planned" | Yes; any migration is HUMAN GATE | M |
| 8 | Agent role, per G-04: a role that can create and update contacts, gigs and activity but cannot send email or change payments | BR-53, T-04 | 0 (G-04 answered) | SQL test in `db/tests` and API tests: agent role refused on `/api/email/send` and payment routes, allowed on gig and contact writes | Migration: HUMAN GATE | M |
| 9 | Deploy to Railway (staging first) with the variables in the README | CAP-23, D-13 | 1 | `GET /api/health` returns ok on the Railway address; login works; `node dist/cli/migrate.js --seed` ran once | Yes (delete the service); spend and publishing: HUMAN GATE | HUMAN GATE |
| 10 | Create the lead-triage service-account user and store its password as a Paperclip secret | CAP-21, BR-52 | 8 | The agent logs in, picks a band, creates a test contact shown with its name as creator; send email refused | Yes (disable the user); credentials: HUMAN GATE | HUMAN GATE |
| 11 | Ian's GW-GIG checks: privacy test with a second band's login, key rotation, what the subscribe page does, anything else that creates fans or gigs | G-09 | None | Written answers in `docs/reviews/gw-gig-checks.md` | Yes | HUMAN GATE (outside this repo) |
| 12 | Rehearse the import twice into a scratch copy of production | BR-46 to BR-50 | 2, 3, 9 | Both runs: no DIFF lines; second run adds nothing; Ian signs off the 20-gig and 20-contact spot check | Yes (scratch database) | M |
| 13 | Cutover day: stop GW-GIG edits, keep the final export, import into production, repeat checks, change the website subscribe link, hide GW-GIG fan, gig and venue screens | BR-55, D-12 | 6, 11, 12, G-03 answered | Cutover check list in `docs/reviews/cutover-<date>.md`, each line with its evidence | No: production import and GW-GIG changes. HUMAN GATE for every action | HUMAN GATE |
| 14 | 48-hour go or no-go, then hold GW-GIG data for the rollback window | BR-56, G-03 | 13 | Written go or no-go in `docs/reviews/` by hour 48 | Rollback is re-entering GW-CRM data into GW-GIG | HUMAN GATE |

## Not planned
| ID | Reason |
|---|---|
| CAP-20 venues screen | On hold until G-06 is answered (DL-013) |
| CAP-22 combined view, T-08 | Not defined until G-15 is answered |
| G-01 credit cost rule | Waits for the credit price |
| G-02 analytics tool | Not chosen; manual clicks stay (BR-26) |
| G-05 full audit log | Default: creator, timestamps and the stage log are enough |
| G-07 distance lookup and lead rules | Later, per Build Plan v2 |
| G-08 success measures | Not chosen |
| G-10 per-account lockout | Waits for a decision on the policy |
| T-02 requests with no Origin | Accepted risk, see Tech Spec |
| UI-OPEN-03 stage colours | Waits for Ian |
