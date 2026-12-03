# GW-CRM — Build Plan

Status: Draft   ·   Owner: Ian   ·   Implements: Business Spec v0.4, Tech Spec v1.3, UI Spec v1.3

`spec-build` may start only after Ian approves the three specs and this plan (constitution 4.1, 6.1). Steps marked **HUMAN GATE** stop and ask before the action, with the exact action and how to undo it.

## Change log
| Version | Date | Change |
|---|---|---|
| 10 Nov 2026 | 10 Nov 2026 | Phases 1 to 9 done; phase 10 (cutover) started. Was `docs/designs/build-plan.md` |
| 3 Dec 2026 | 3 Dec 2026 | Moved to `docs/plan.md` in the spec plan format. Remaining work split into steps tied to Business Spec IDs. Phases 1 to 9 kept below as history. Import rules moved to the Business Spec (BR-46 to BR-50) |
| 3 Dec 2026 (b) | 3 Dec 2026 | Fixes from the plan review: named gated actions in step 9; spec-first sub-steps in 4, 7, 8; step 10 depends on 9; plan approval in step 0; 22 memberships sourced; UI-OPEN-02 placed. Defects found in review added as steps A1 to A8 |
| 3 Dec 2026 (c) | 3 Dec 2026 | Ian's answers (DL-015 to DL-020): step 7 is the Users page and self-service reset; step 8 builds the agent role; new steps A9 (client name out of calendar events), A10 (paid date any date), 15 (per-contact tracking) and 16 (pipeline revision, waiting for Ian's list) |
| 3 Dec 2026 (d) | 3 Dec 2026 | Fixes from the second review (`docs/reviews/ui-spec-v1.2-and-plan-c-2026-12-03.md`) and Ian's acceptance of its defaults (DL-021): production deploy gate PD named and used by every migration step; new steps A11 to A16 for defects found in review; step 9 waits for every A step; step 13 waits for step 7 and names each gated command; spec-first text in 7, 8 and A6; A9 now changes the event title; repeat restore moved to step 14; step 16 moved to Not planned until Ian's list arrives; closed gaps listed |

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

**PD, the production deploy gate.** Every step that reaches production goes through this named action: the Operator deploys commit `<sha>` to the Railway production service; on start the container runs `dist/cli/migrate.js`, which applies every pending migration (list them by number in the request). HUMAN GATE each time. Undo: redeploy the previous commit; a migration that already ran is undone only by a further migration (constitution 8.9). Take a Railway backup first when the deploy applies a migration.

| Step | Goal | IDs satisfied | Depends on | Verification | Reversible? | Tier |
|---|---|---|---|---|---|---|
| 0 | Ian answers the open gaps that block particular steps (G-26 before step 10; G-27 and G-29 before step 7; G-28 before step 15; UI-OPEN-07 before step A6; G-03 before step 13; G-31 and G-32 any time, defaults stand meanwhile), then approves the three specs and this plan. A third, short spec-critique runs first, because the specs changed after the second review | All | None | Third review in `docs/reviews/`; all three specs and `docs/plan.md` show `Status: Approved`; `python3 .spec/trace_check.py` prints PASS | Yes | HUMAN GATE |
| 1 | Baseline verify of what phases 1 to 9 built, per ID | BR-01 to BR-05, BR-07 to BR-45, BR-47 to BR-49, BR-51, BR-60 to BR-62 | 0 | `spec-verify` on those IDs; the five `verify.commands` pass; manual check list for screen-only rules (archive confirm, Do not email chip, read-only controls, latest 8, phone layout) | Yes (report only) | L |
| A1 | Unsubscribe link never changes a bounced or suppressed status, and undo never subscribes them; the page tells a bounced or blocked address "This address is not on the list" with no buttons | BR-33, BR-34, T-16 | 0 | Tests: bounced and suppressed contacts each confirm unsubscribe then undo, and stay bounced or suppressed; existing subscribe tests pass; manual check of S-17 for a bounced address | New migration replacing `public_set_subscription`: reversible by a further migration; production: PD | M |
| A2 | Fee quoted and budget held to the money rule as exact text, and fee changes refused on archived gigs. Add `CHECK (amount > 0)` on payments in a new migration. Lock the gig row when changing a payment | BR-40, BR-10, T-11, T-23 | 0 | Tests: fee `1500.005` refused, `1500.50` stored exactly, fee edit on an archived gig refused; payment of 0 refused by the database; `liveGig` takes `FOR UPDATE` (code inspection plus a test that a payment on a gig archived in the same transaction is refused) | New migration: reversible by a further migration; production: PD | M |
| A3 | Link builder never pre-fills the campaign from the gig title, and uses a neutral placeholder. A link for a gig with no contact is refused by the server, and the builder says "Add a contact to this gig first" | BR-24, BR-25, T-12, T-26 | 0 | Web test of the builder's initial state; API test: link for a gig with no contact refused; manual check in a gig drawer | Yes | S |
| A4 | Production refuses `EMAIL_PROVIDER=log` | BR-31, T-13 | 0 | Test: `loadConfig` with `NODE_ENV=production` and `EMAIL_PROVIDER=log` throws | Yes | S |
| A5 | Follow-ups: replies owed and payments say how long overdue; Mark paid asks for the date received, today pre-filled | BR-20, BR-43, UI-OPEN-04, UI-OPEN-06 | 0 | Web tests of the wording for date-only rows; manual check of the date prompt | Yes | S |
| A6 | Escape closes the top sheet only, on every dialog and drawer; archived-gig money message matches what the screen allows. If Ian chooses restore for UI-OPEN-07, spec first: Business Spec BR-10 and UI Spec S-04 | BR-10, UI-OPEN-05, UI-OPEN-07 | 0 (Ian chooses restore or reword for UI-OPEN-07) | Manual check list: composer, Calendar, Email settings, Subscribers, link builder, gig drawer over contact drawer; browser test once step 5 exists | Yes | S |
| A7 | Daily email cap holds under concurrent sends | BR-30, T-14 | 0 | Test: with the cap at 1, two sends at once give one sent and one `daily_limit` | Yes | S |
| A8 | Fill test gaps: the 12-character password rule in `create-user`, the read-only calendar share exception, and read-only refusal on venues | BR-06, BR-03, T-10, T-27 | 0 | Tests: an 11-character password exits non-zero and creates nothing; a connected read-only member shares a calendar and gets 200; a read-only member's `POST /api/venues` is refused | Yes | S |
| A9 | Calendar events never carry the client's name or the gig title: remove the "Contact:" line, and build the title from band, event type and venue | BR-38, BR-61, T-18 | 0 | Test: the event sent to Google for a gig titled "Smith wedding" with a client holds neither in summary or description, in the band calendar and as a member's guest entry | Yes | S |
| A10 | A payment's paid date can be any date; remove the "cannot be in the future" message | BR-43, T-19 | 0 | Test: a paid date a month ahead is accepted; the import still never dates a payment in the future; the message no longer exists in `web/src/api.ts` | Yes | S |
| A11 | The subscriber export holds subscribed people only: remove the Who choice from the screen and the `status` filter from the route | BR-36, T-24, UI-OPEN-08 | 0 | API test: `status=unsubscribed` (and bounced, suppressed) is refused or ignored, and only subscribed people are returned; manual check of S-15 | Yes | S |
| A12 | The public form subscribes nobody when any contact with that email, archived ones included, is unsubscribed, bounced or suppressed | BR-33, T-21 | 0 | Test: archive an unsubscribed contact, submit the form with that email, then nobody is subscribed and the answer is the same as for a new address | New migration replacing `public_subscribe`: reversible by a further migration; production: PD | S |
| A13 | Rate limits use the real caller address: trust only Railway's one proxy hop | BR-05, BR-32, T-22 | 0 | Test: eleven logins in a minute with a different `X-Forwarded-For` each time, then the eleventh is refused; the same for the sixth sign-up | Yes | S |
| A14 | A gig's contact and venue can be set and changed in the drawer, and the contact's name opens the contact drawer | CAP-04, CAP-20, BR-12, UI-OPEN-09 | 0 | API test: PATCH sets and clears `contact_id` and `venue_id`, another band's contact refused; manual check in the drawer | Yes | S |
| A15 | The contact's local flag can be seen and set in the drawer | CAP-07, T-25, UI-OPEN-10 | 0 | API test: PATCH sets `is_local`, and the export's Local only filter returns that contact; manual check | Yes | S |
| A16 | The composer says why Send is disabled when sending is not turned on for the server | BR-31, UI-OPEN-11 | 0 | Web test of the composer's message when `can_send` is false; manual check | Yes | S |
| 2 | Import checks the 82 gigs and the 22 band memberships | BR-46, T-03 | 0 | New expected counts in `src/cli/import.ts:EXPECTED`; unit tests that a wrong gig count and a wrong membership count each print DIFF | Yes | S |
| 3 | Test the import command's `--dry-run` and `--yes` guards | BR-50, T-07 | 0 | Test: dry run leaves the database unchanged; load without `--yes` exits non-zero and writes nothing | Yes | S |
| 4 | Show, add, edit and remove contact roles in the contact drawer. Spec first: UI Spec UI-OPEN-01 and S-07, Tech Spec T-06 and API table | BR-16, T-06, UI-OPEN-01 | 0 | API tests for role create, edit, delete, another band refused, read-only refused; manual check in the drawer | Yes (new routes, no migration) | M |
| 5 | Browser smoke tests: login, band switch, move a gig, plan deposit and balance, read-only sees no enabled edit control, phone width 390px | BR-03, BR-07, BR-10, BR-17, BR-41, T-01 | 0 | `npx playwright test` passes locally against a scratch database; added to `verify.commands` | Yes | M |
| 6 | Backups: turn on Railway automated Postgres backups and restore one into a scratch database | BR-54, T-09 | 9 | Written record in `docs/reviews/` of the restore: date, size, app starts on the copy, row counts match | Backup: yes. Spend: HUMAN GATE | HUMAN GATE |
| 7 | Users page (add, edit, suspend, restore, send reset) and self-service password reset by email. Spec first: Tech Spec section 2 (`membership.suspended_at`, `password_reset`) and section 5 (the planned Users and reset routes) brought to their final shape, UI Spec S-21 and S-22 confirmed against Ian's answers to G-27 and G-29 | CAP-02, CAP-03, BR-06, BR-57, BR-58, T-05, UI-OPEN-02, G-27, G-29 | 0, A13 | API tests: reset answers the same for unknown emails and suspended logins, and sends nothing to either; link single use and expiring; 12-character rule; suspend refuses the next request in that band and restore allows it; a person suspended in every band cannot sign in; non-admin refused; another band refused; agent role not accepted on add; an admin cannot suspend themselves or demote the last admin. Manual check of S-21 and S-22 states | Migration: reversible by a further migration; production: PD | M |
| 8 | Agent role: create and update contacts, gigs and activity, never send email, export, touch payments, the fee or the budget; every change attributed. Spec first: Tech Spec section 2 (`agent` role value, `updated_by` on contact and gig), section 4 Agent access and the API refusals brought to their final shape; extra rights only after G-26 is answered and the spec updated | BR-52, BR-53, BR-59, T-04 | 0 | SQL test in `db/tests` and API tests: agent refused on `/api/email/send`, `/api/email/test`, the export and every payment route, and on fee, fee note and budget changes; allowed on gig, contact and activity writes, with `updated_by` set to the agent; web app hides send, export and money controls for the agent role | Migration: reversible by a further migration; production: PD | M |
| 9 | Deploy to Railway, staging first, then production. Named gated actions: (a) create the Railway project and Postgres (spend; undo: delete the project); (b) generate `FORM_SECRET` and `CALENDAR_KEY` per environment, different for staging and production, and never rotate production's once links go out (undo: none for production); (c) set SendGrid and Google keys (undo: revoke the key); (d) run `node dist/cli/migrate.js --seed` once; (e) create Ian's admin login with `create-user` (undo: disable the login); (f) deploy the service to production through PD | CAP-23, D-13 | 1, A1 to A16 | `GET /api/health` returns ok on each Railway address; Ian logs in; `npm test` passed on the deployed commit | Yes until production holds real data; every action above is HUMAN GATE | HUMAN GATE |
| 10 | Create the lead-triage service-account user and store its password as a Paperclip secret | CAP-21, BR-52 | 8, 9 | The agent logs in, picks a band, creates a test contact shown with its name as creator; send email refused | Yes (disable the user); credentials: HUMAN GATE | HUMAN GATE |
| 11 | Ian's GW-GIG checks: privacy test with a second band's login, key rotation, what the subscribe page does, anything else that creates fans or gigs | G-09 | None | Written answers in `docs/reviews/gw-gig-checks.md` | Yes | HUMAN GATE (outside this repo) |
| 12 | Rehearse the import twice into a local scratch database loaded from a fresh export | BR-46 to BR-50, G-18 | 2, 3 | Both runs: every DIFF line explained in the report; second run adds nothing; Ian signs off the 20-gig and 20-contact spot check | Yes (scratch database) | M |
| 13 | Cutover day. Named gated actions, each with its undo: (a) set GW-GIG fan, gig and venue editing off (undo: turn it back on); (b) export the final CSVs to `exports/<date>/`, never committed (undo: none needed); (c) take a Railway backup, then run `npm run import -- --dir exports/<date> --yes` with `DATABASE_URL` set to production, and explain every DIFF (G-18) (undo: restore the backup from (c)); (d) repeat the spot checks; (e) each imported person sets a password through the reset page (BR-49); (f) point the website's subscribe link at `/subscribe/<band slug>` (undo: point it back); (g) hide the GW-GIG fan, gig and venue screens (undo: show them) | BR-49, BR-55, D-12 | 6, 7, 9, 11, 12, G-03 answered | Cutover check list in `docs/reviews/cutover-<date>.md`, each line with its evidence | No: production import and GW-GIG changes. HUMAN GATE for every action | HUMAN GATE |
| 14 | Restore a production backup taken after step 13 into a scratch database; then the 48-hour go or no-go by Ian, then hold GW-GIG data for the rollback window | BR-54, BR-56, G-03 | 13 | Written record of the restore (as step 6) and a written go or no-go signed by Ian in `docs/reviews/` by hour 48 | Rollback re-enters GW-CRM data into GW-GIG by hand (G-03) | HUMAN GATE |
| 15 | Per-contact tracking links: a token per contact link, public `/l/<token>` that records the open on the contact and gig and redirects. Spec first: done in Tech Spec v1.3 (ADR-09, T-20, tracking section) | D-09, BR-24, BR-26, T-20, G-28 | 0, A3 | Tests: two contacts get different tokens; an open writes a `link_click` and an activity entry and redirects with the UTM values; the stored open holds no IP address or browser details; unknown token records nothing; another band's data never shown; rate limit holds | Migration: reversible by a further migration; production: PD | M |

## Not planned
| ID | Reason |
|---|---|
| CAP-20 venues screen | On hold until G-06 is answered (DL-013) |
| CAP-22 combined view, T-08 | Not defined until G-15 is answered |
| G-01 credit cost rule | Waits for the credit price |
| G-02 analytics tool | Site analytics only: not chosen. Per-contact link opens are step 15 (DL-017) |
| G-05 full audit log | Default: creator, timestamps and the stage log are enough |
| G-07 distance lookup and lead rules | Later, per Build Plan v2 |
| G-08 success measures | Not chosen |
| G-10 per-account lockout | Waits for a decision on the policy |
| T-15, T-17 | Accepted for now, see Tech Spec |
| T-02 requests with no Origin | Closed: accepted as ADR-08 |
| UI-OPEN-03 stage colours | Waits for Ian |
| D-08 and G-13 stage revision (was step 16) | Waits for Ian's list. When it arrives, a spec-first update (Business Spec D-08, BR-07, BR-11, BR-12, BR-38, BR-45, BR-47; UI Spec pipeline and stage colours) writes a new step with its verification and gate, and the plan gets a new revision |
| G-31 erasing a person's data | Default: the Operator does it in the database on Ian's written request |
| G-32 email uniqueness among archived contacts | Default: unique among contacts not archived; consent handled by A12 |
| Closed gaps G-04, G-11, G-12, G-14, G-16, G-17, G-19 to G-25, G-30 | No work beyond the steps that carry their BR or T IDs |
