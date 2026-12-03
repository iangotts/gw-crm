# GW-CRM — Build Plan

Status: Draft   ·   Owner: Ian   ·   Implements: Business Spec v0.2, Tech Spec v1.1, UI Spec v1.1

`spec-build` may start only after Ian approves the three specs and this plan (constitution 4.1, 6.1). Steps marked **HUMAN GATE** stop and ask before the action, with the exact action and how to undo it.

## Change log
| Version | Date | Change |
|---|---|---|
| 10 Nov 2026 | 10 Nov 2026 | Phases 1 to 9 done; phase 10 (cutover) started. Was `docs/designs/build-plan.md` |
| 3 Dec 2026 | 3 Dec 2026 | Moved to `docs/plan.md` in the spec plan format. Remaining work split into steps tied to Business Spec IDs. Phases 1 to 9 kept below as history. Import rules moved to the Business Spec (BR-46 to BR-50) |
| 3 Dec 2026 (b) | 3 Dec 2026 | Fixes from the plan review: named gated actions in step 9; spec-first sub-steps in 4, 7, 8; step 10 depends on 9; plan approval in step 0; 22 memberships sourced; UI-OPEN-02 placed. Defects found in review added as steps A1 to A8 |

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

"Spec first" means: before any code, update the named spec sections, bump the version with a changelog line, log any decision, and run `python3 .spec/trace_check.py` (constitution 3.1, 3.2). That update is its own commit, separate from the code (AGENTS.md).

| Step | Goal | IDs satisfied | Depends on | Verification | Reversible? | Tier |
|---|---|---|---|---|---|---|
| 0 | Ian answers the open gaps that block steps (G-04, G-11, G-13, G-14, G-20 at least; the others keep their defaults unless he says otherwise), then approves the three specs and this plan | All | None | All three specs and `docs/plan.md` show `Status: Approved`; `python3 .spec/trace_check.py` prints PASS | Yes | HUMAN GATE |
| 1 | Baseline verify of what phases 1 to 9 built, per ID | BR-01 to BR-05, BR-07 to BR-45, BR-47 to BR-49, BR-51 | 0 | `spec-verify` on those IDs; the five `verify.commands` pass; manual check list for screen-only rules (archive confirm, Do not email chip, read-only controls, latest 8, phone layout) | Yes (report only) | L |
| A1 | Unsubscribe link never changes a bounced or suppressed status, and undo never subscribes them | BR-33, BR-34, T-16 | 0 | Tests: bounced and suppressed contacts each confirm unsubscribe then undo, and stay bounced or suppressed; existing subscribe tests pass | New migration replacing `public_set_subscription`: reversible by a further migration; applying to production is HUMAN GATE | M |
| A2 | Fee quoted and budget held to the money rule as exact text, and fee changes refused on archived gigs. Add `CHECK (amount > 0)` on payments in a new migration | BR-40, BR-10, T-11 | 0 | Tests: fee `1500.005` refused, `1500.50` stored exactly, fee edit on an archived gig refused; payment of 0 refused by the database | New migration: reversible by a further migration; production is HUMAN GATE | M |
| A3 | Link builder stops pre-filling the campaign from the gig title and uses a neutral placeholder | BR-24, T-12 | 0 (G-20 answered) | Web test of the builder's initial state; manual check in a gig drawer | Yes | S |
| A4 | Production refuses `EMAIL_PROVIDER=log` | BR-31, T-13 | 0 | Test: `loadConfig` with `NODE_ENV=production` and `EMAIL_PROVIDER=log` throws | Yes | S |
| A5 | Follow-ups: replies owed and payments say how long overdue; Mark paid asks for the date received, today pre-filled | BR-20, BR-43, UI-OPEN-04, UI-OPEN-06 | 0 | Web tests of the wording for date-only rows; manual check of the date prompt | Yes | S |
| A6 | Escape closes the top sheet only, on every dialog and drawer; archived-gig money message matches what the screen allows | BR-10, UI-OPEN-05, UI-OPEN-07 | 0 (Ian chooses restore or reword for UI-OPEN-07) | Manual check list: composer, Calendar, Email settings, Subscribers, link builder, gig drawer over contact drawer; browser test once step 5 exists | Yes | S |
| A7 | Daily email cap holds under concurrent sends | BR-30, T-14 | 0 | Test: with the cap at 1, two sends at once give one sent and one `daily_limit` | Yes | S |
| A8 | Test the 12-character password rule in `create-user` | BR-06, T-10 | 0 | Test: an 11-character password exits non-zero and creates nothing | Yes | S |
| 2 | Import checks the 82 gigs and the 22 band memberships | BR-46, T-03 | 0 | New expected counts in `src/cli/import.ts:EXPECTED`; unit tests that a wrong gig count and a wrong membership count each print DIFF | Yes | S |
| 3 | Test the import command's `--dry-run` and `--yes` guards | BR-50, T-07 | 0 | Test: dry run leaves the database unchanged; load without `--yes` exits non-zero and writes nothing | Yes | S |
| 4 | Show, add, edit and remove contact roles in the contact drawer. Spec first: UI Spec UI-OPEN-01 and S-07, Tech Spec T-06 and API table | BR-16, T-06, UI-OPEN-01 | 0 | API tests for role create, edit, delete, another band refused, read-only refused; manual check in the drawer | Yes (new routes, no migration) | M |
| 5 | Browser smoke tests: login, band switch, move a gig, plan deposit and balance, read-only sees no enabled edit control, phone width 390px | BR-03, BR-07, BR-10, BR-17, BR-41, T-01 | 0 | `npx playwright test` passes locally against a scratch database; added to `verify.commands` | Yes | M |
| 6 | Backups: turn on Railway automated Postgres backups and restore one into a scratch database. Repeat the restore after step 13 with real data | BR-54, T-09 | 9 | Written record in `docs/reviews/` of each restore: date, size, app starts on the copy, row counts match | Backup: yes. Spend: HUMAN GATE | HUMAN GATE |
| 7 | Password reset and invite screens, per G-11. Spec first: Business Spec CAP-02, CAP-03 and G-11 closed; Tech Spec T-05; UI Spec UI-OPEN-02 and new screens | CAP-02, CAP-03, BR-06, T-05, UI-OPEN-02 | 0 (G-11 answered) | API tests: reset token single use and expiring, 12-character rule, another band refused; manual check of both screens. If G-11 says admin-set only, this step moves to Not planned | Yes; any migration is HUMAN GATE | M |
| 8 | Agent role, per G-04: can create and update contacts, gigs and activity but cannot send email or change payments. Spec first: Business Spec G-04 closed and BR-53 updated; Tech Spec T-04, Agent access and role list; decision log entry | BR-53, T-04 | 0 (G-04 answered) | SQL test in `db/tests` and API tests: agent role refused on `/api/email/send` and payment routes, allowed on gig and contact writes | Migration: HUMAN GATE | M |
| 9 | Deploy to Railway, staging first, then production. Named gated actions: (a) create the Railway project and Postgres (spend; undo: delete the project); (b) generate `FORM_SECRET` and `CALENDAR_KEY` per environment, different for staging and production, and never rotate production's once links go out (undo: none for production); (c) set SendGrid and Google keys (undo: revoke the key); (d) run `node dist/cli/migrate.js --seed` once; (e) create Ian's admin login with `create-user` (undo: disable the login) | CAP-23, D-13 | 1, A1 to A4 | `GET /api/health` returns ok on each Railway address; Ian logs in; `npm test` passed on the deployed commit | Yes until production holds real data; every action above is HUMAN GATE | HUMAN GATE |
| 10 | Create the lead-triage service-account user and store its password as a Paperclip secret | CAP-21, BR-52 | 8, 9 | The agent logs in, picks a band, creates a test contact shown with its name as creator; send email refused | Yes (disable the user); credentials: HUMAN GATE | HUMAN GATE |
| 11 | Ian's GW-GIG checks: privacy test with a second band's login, key rotation, what the subscribe page does, anything else that creates fans or gigs | G-09 | None | Written answers in `docs/reviews/gw-gig-checks.md` | Yes | HUMAN GATE (outside this repo) |
| 12 | Rehearse the import twice into a local scratch database loaded from a fresh export | BR-46 to BR-50, G-18 | 2, 3 | Both runs: every DIFF line explained in the report; second run adds nothing; Ian signs off the 20-gig and 20-contact spot check | Yes (scratch database) | M |
| 13 | Cutover day: stop GW-GIG edits, keep the final export, import into production, explain every DIFF (G-18), repeat spot checks, change the website subscribe link, hide GW-GIG fan, gig and venue screens | BR-55, D-12 | 6, 9, 11, 12, G-03 answered | Cutover check list in `docs/reviews/cutover-<date>.md`, each line with its evidence | No: production import and GW-GIG changes. HUMAN GATE for every action | HUMAN GATE |
| 14 | 48-hour go or no-go by Ian, then hold GW-GIG data for the rollback window | BR-56, G-03 | 13 | Written go or no-go signed by Ian in `docs/reviews/` by hour 48 | Rollback is re-entering GW-CRM data into GW-GIG | HUMAN GATE |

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
| G-17 removing members | Default: operator does it in SQL |
| T-15, T-17 | Accepted for now, see Tech Spec |
| T-02 requests with no Origin | Closed: accepted as ADR-08 |
| UI-OPEN-03 stage colours | Waits for Ian |
