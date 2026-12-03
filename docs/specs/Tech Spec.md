# GW-CRM — Tech Spec v1.0

Implements: Business Spec v0.1   ·   Status: Draft   ·   Owner: Ian

GW-CRM is a Node and TypeScript API over Postgres, with a React and Vite front end. Row-level security in the database keeps each band's data apart.

## Change log
| Version | Date | Change | IDs touched |
|---|---|---|---|
| 0.x | 10 Nov 2026 | Design document `docs/designs/tech-spec.md`, brought in line with the code after the 10 Nov drift report | None (no IDs then) |
| 1.0 | 3 Dec 2026 | Moved to `docs/specs/`. Put in the spec template: behaviour by capability, verification strategy, decisions, technical gap register and traceability to the Business Spec. Security section now names every `withSystem` caller (calendar token reads were missing). No behaviour changed | All |

## 1. Architecture overview

| Layer | Choice | Notes |
| --- | --- | --- |
| Database | Postgres 15 or later | Row-level security, composite foreign keys. 15 is the minimum because the schema uses `ON DELETE SET NULL (column)` |
| API | Node 20 or later (Node 22 in the container), Fastify 5, `pg`, `zod` | Server-side sessions, validation on every body |
| Web | React 18, Vite, TypeScript | In `web/`, served by the API from `web/dist` |
| Tests | Vitest | About 185 backend cases in `test/` (need `DATABASE_URL`), about 30 web cases in `web/src/*.test.ts`, and the SQL tenant isolation tests in `db/tests`. No browser tests yet |
| Repo | github.com/iangotts/gw-crm | One migration per change in `db/migrations` |

In production one process serves `/api` and the built web app. Any other GET falls back to `index.html`.

### Deployment (CAP-23, D-13)

- One Railway project: a Postgres database and one service built from the `Dockerfile`.
- The `Dockerfile` builds the API and `web/dist` into one `node:22-slim` image, which runs as `node` on port 3000.
- On every start the container runs `dist/cli/migrate.js`, then the server. `migrate.js` applies new migrations without psql, under advisory lock `727274`, so two starting containers can't migrate at once.
- `railway.json` sets the health check to `GET /api/health` (it runs `SELECT 1`) and restarts on failure.
- The variables are listed in `.env.example` and in the root `README.md`.

## 2. Data model

| Table | Holds |
| --- | --- |
| app\_user, tenant, membership | Logins, bands, and role per band |
| contact, contact\_role, subscription | People, their roles, email consent (subscribed, unsubscribed, bounced, suppressed) |
| venue | Reference list of places, not prospects |
| gig, gig\_member, payment | Leads and bookings, who plays, planned and received payments |
| gig\_money (view) | Fee, scheduled, received, outstanding and payment state per gig, computed under the caller's row-level security |
| activity | Calls, voicemails, texts, emails, notes, tasks. Sent emails also store subject, recipient, delivery status, provider message id and a request id |
| email\_settings | Per band: who mail comes from and where replies go |
| calendar\_connection, calendar\_share, calendar\_settings | Each person's Google sign-in, which calendars each band may check, and where confirmed gigs go |
| gig\_calendar\_event, gig\_calendar\_problem | The Google event for each gig, and the last sync problem |
| link\_target, outbound\_link, link\_click | UTM tracking |
| template | Reusable message text |
| import\_mapping, import\_id\_map | One-time import rules and old-to-new IDs |
| session | Server-side login sessions |
| schema\_migrations | Which migrations have been applied |

Dates are handled as plain `YYYY-MM-DD` text.

Money amounts are text matching `^\d{1,8}(\.\d{1,2})?$` and greater than 0, a rule both the server and the web app check. All sums and payment states (Unpaid, Part paid, Paid, Overpaid) are computed in the database in exact decimal by `gig_money`. The web app only formats them.

## 3. Behaviour by capability

Where each rule is enforced. "DB" means a constraint, a row-level security policy or a view in `db/migrations`; "server" means `src/`; "client" means `web/src/`. Where a rule is enforced in more than one place, the database is the one that holds when the others have a bug.

| CAP | Rules | Enforced where |
|---|---|---|
| CAP-01 | BR-01, BR-02, BR-05, BR-06 | DB: row-level security on every tenant table, `visible_tenants()`, `auth_lookup(email)` (0001, 0002, 0007). Server: `src/auth.ts:authenticate` re-reads the role per request; `src/db.ts:withTenant`; login rate limit in `src/app.ts`; dummy hash for unknown users in `src/passwords.ts`; 12-character minimum in `src/cli/create-user.ts` |
| CAP-02 | BR-02, BR-04, BR-06 | DB: only `is_admin()` can write `membership`. Server: `src/cli/create-user.ts` (no screen yet, T-05) |
| CAP-03 | BR-06 | Not built (T-05, G-11) |
| CAP-04 | BR-13, BR-14 | DB: lead block columns and checks on `gig` (0004). Server: `src/routes/gigs.ts` zod schema |
| CAP-05 | BR-03, BR-07, BR-08, BR-09, BR-10, BR-11, BR-12 | DB: stage and postponed checks on `gig`. Server: `src/routes/gigs.ts` PATCH (clears postponed and lost reason, logs stage change). Client: order and card flags in `web/src/stages.ts`; archive confirm in `GigDrawer.tsx` |
| CAP-06 | BR-13, BR-14 | DB and server as CAP-04 |
| CAP-07 | BR-15, BR-16, BR-17 | DB: `contact_email_key` unique on (tenant, email); `contact_role` (0004); `tags` array. Server: `src/routes/contacts.ts` maps 23505 to `email_exists`. Client: Do not email chip in `Contacts.tsx`. Roles cannot yet be added from the API (T-06) |
| CAP-08 | BR-18, BR-19 | DB: activity kind check, only tasks carry due and completed (0005). Server: `src/routes/activity.ts` |
| CAP-09 | BR-20, BR-21, BR-44 | Server: `GET /api/followups`. Client: `FollowUps.tsx`, overdue wording in `web/src/activity.ts`. No scheduler or sender exists in the server, which runs only an hourly session purge |
| CAP-10 | BR-22 | DB: unique (tenant, name) on `template`. Client: `renderTemplate` in `web/src/activity.ts` |
| CAP-11 | BR-23, BR-24, BR-25, BR-26 | Server: `src/links.ts:tagUrl`, `src/routes/links.ts`. DB: `link_click.origin` |
| CAP-12 | BR-17, BR-21, BR-27, BR-28, BR-29, BR-30, BR-31 | Server: `src/routes/email.ts`, `src/email.ts`. DB: a sent email's activity row is locked against edits; unique request id |
| CAP-13 | BR-32, BR-33, BR-34 | DB: SECURITY DEFINER `public_subscribe`, `public_set_subscription` (0009). Server: `src/routes/public.ts`, `src/tokens.ts`, per-route rate limits |
| CAP-14 | BR-35 | Server: `PUT /api/contacts/:id/subscription` in `src/routes/subscribers.ts` |
| CAP-15 | BR-36 | Server: `GET /api/export/subscribers` (write guard), `src/csv.ts` |
| CAP-16 | BR-04, BR-37, BR-38, BR-39 | Server: `src/calendar.ts`, `src/google.ts`, `src/routes/calendar.ts`. DB: `calendar_share`, `gig_calendar_problem` (0011) |
| CAP-17 | BR-10, BR-40, BR-41, BR-42, BR-43, BR-44 | DB: `gig_money` view, payment checks (0012). Server: `src/routes/payments.ts`. Client: `web/src/money.ts:validAmount` mirrors the server rule |
| CAP-18 | BR-45 | Server: `askForTestimonial` in `src/routes/gigs.ts` |
| CAP-19 | BR-46, BR-47, BR-48, BR-49, BR-50, BR-51 | Server: `src/import/plan.ts` (pure), `src/import/rules.ts`, `src/import/load.ts` (idempotent), `src/cli/import.ts` (`--dry-run`, `--yes`, `EXPECTED` counts). Repo: `.gitignore` |
| CAP-20 | BR-01 | Server: `src/routes/venues.ts` (list and add only) |
| CAP-21 | BR-52, BR-53 | Section "Agent access". BR-53 is not enforced by the API (T-04) |
| CAP-22 | | Not built (T-08) |
| CAP-23 | BR-54, BR-55, BR-56 | Deployment above. Backups and the switch are not built (`docs/plan.md`) |

## 4. Security, privacy, residency

- Every tenant table has `tenant_id`. Foreign keys are composite `(tenant_id, id)`, so a row cannot point into another band.
- Row-level security is on and forced. The app runs as the `crm_app` role (no login), set per transaction with `SET LOCAL ROLE`.
- Per transaction the API sets `app.user_id`, `app.tenant_ids` and `app.role`. Helper functions `writes_allowed()` and `is_admin()` enforce roles. Read-only members cannot write even if the API has a bug.
- Superusers bypass row-level security, so the app never runs requests as one. Only sessions, migrations, the seed, the import and `create-user` use the owner connection (`withSystem`), plus `src/calendar.ts` to read and mark a person's encrypted Google refresh token, which `crm_app` cannot read (DL-012).
- Login goes through the SECURITY DEFINER function `auth_lookup(email)`.
- Public pages go through four more SECURITY DEFINER functions: `public_tenant`, `public_subscribe`, `public_contact_info` and `public_set_subscription`. They are the only way a request with no login touches tenant data.
- Passwords use scrypt. Sessions are stored server-side as a SHA-256 token hash and sent in a SameSite=Lax, HttpOnly cookie. The role is read again on every request.
- Non-GET requests are checked against allowed origins. Login is limited to 10 tries a minute per address, and the public forms have their own rate limits.
- The subscribe form and unsubscribe links are signed with HMAC using `FORM_SECRET`. Unsubscribe links never expire. A form token is refused if it is under 3 seconds or over 2 hours old.
- Google refresh tokens are stored encrypted with AES-256-GCM using `CALENDAR_KEY`.
- Tests were mutation-checked: they fail if row-level security or the role switch is removed.

### Agent access (CAP-21, D-11)

Decided 10 Nov 2026: the Band Ops agents log in as a service-account user with a fixed role, not with an API token.

- The service account is an ordinary `app_user`, for example `agent-lead-triage@…`, created with `npm run create-user` and a membership in each band it works for. Its password (12 characters or more) is stored as a Paperclip secret for that agent only.
- The agent calls `POST /api/login`, keeps the `gwcrm_session` cookie, and calls `POST /api/session/tenant` to pick the band. When a call returns 401 because the session ended, it logs in again.
- Requests with no `Origin` header pass the origin check, so a server-side agent needs no entry in `ALLOWED_ORIGINS`.
- Everything the agent writes is attributed to the service account (`created_by`), so its actions show separately in the activity log.
- Role: `member` is the narrowest role that can create contacts and gigs. It can also send email (`POST /api/email/send`) and edit any gig. Nothing in the API stops that, so until a narrower role exists, the "nothing sent without approval" rule depends on the agent's own approval gates. `read_only` can't write, and `admin` must not be used.
- Open: whether to add a dedicated agent role in the database that can create and update contacts, gigs and activity but cannot send email or change payments.

## 5. Integrations and third parties

### API

Most routes need a login and an active band, and writes also need a member or admin role. The exceptions are marked in the table.

| Area | Routes |
| --- | --- |
| Health | GET /api/health (no login) |
| Login | POST /api/login (no login), POST /api/logout, GET /api/me, POST /api/session/tenant |
| Gigs | GET and POST /api/gigs, GET and PATCH /api/gigs/:id |
| Money | GET /api/gigs/:id/money, POST /api/gigs/:id/payments, POST /api/gigs/:id/payments/plan, PATCH and DELETE /api/payments/:id |
| Contacts | GET and POST /api/contacts, GET /api/contacts/tags, GET and PATCH /api/contacts/:id |
| Subscribers | GET /api/subscribers/summary, GET /api/export/subscribers (admin and member), PUT /api/contacts/:id/subscription |
| Activity | GET and POST /api/activity, PATCH /api/activity/:id, GET /api/followups |
| Email | GET and PUT /api/email/settings (PUT is admin only), POST /api/email/test, POST /api/email/send |
| Calendar | GET /api/calendar/status, GET /api/calendar/connect, GET /api/calendar/callback (Google redirect), GET /api/calendar/calendars, PUT /api/calendar/share, PUT and DELETE /api/calendar/settings (admin only), DELETE /api/calendar/connection, GET /api/gigs/:id/calendar, POST /api/gigs/:id/calendar/sync |
| Templates | GET and POST /api/templates, PATCH /api/templates/:id |
| Links | GET and POST /api/link-targets, PATCH /api/link-targets/:id, GET and POST /api/links, POST /api/links/:id/clicks |
| Venues | GET and POST /api/venues |
| Public (no login) | GET /api/public/band/:slug, POST /api/public/band/:slug/subscribe, GET and POST /api/public/unsubscribe/:token, POST /api/public/resubscribe/:token |

### Email (CAP-12, D-06)

- Sending uses SendGrid when `SENDGRID_API_KEY` is set. Without a key, local work keeps mail in memory and production refuses to send.
- A person presses Send every time. The request id makes a send safe to retry, and the provider is called outside any database transaction.
- Unfilled placeholders, and bounced or suppressed addresses, are refused. An unsubscribed person needs an explicit confirm.
- At most `EMAIL_DAILY_CAP` messages are sent per band in 24 hours.
- Sent emails cannot be edited. Open and click tracking are off.

### Google Calendar (CAP-16, D-07)

- Each person connects their own calendar and chooses which of their calendars each band may check. The band sees only busy times.
- A gig that is Confirmed (and not postponed) or Played, not archived, and dated has an event in the band's chosen calendar. The event is updated when the gig changes and removed otherwise. Fees and notes never go in it.
- Sync runs one gig at a time, skips unchanged events, and never fails a gig save. A problem is stored in `gig_calendar_problem` and shown on the gig.

### UTM links (CAP-11, D-09)

A tagged link is built on the server from a saved link or a one-off web address.

- Only http and https addresses are accepted.
- Any utm\_ value already on the address is replaced. Other parameters and the fragment are kept.
- Values are lower-cased and made link-safe.
- Source, medium, campaign and content are stored on the link record, and a note with the address is added to the activity log.
- No contact identifier goes in the address, so a visit shows which link worked, not who clicked.
- Clicks are recorded by hand (origin manual) until an analytics tool is chosen.

## 6. Verification strategy

Commands, all listed in `.spec/config.json` under `verify.commands`. The backend and SQL tests need `DATABASE_URL` pointing at a scratch database the login owns.

| Command | What it proves | Count on 3 Dec 2026 |
|---|---|---|
| `npm run typecheck` | API types | Pass |
| `npm test` | API behaviour against a real Postgres, including isolation between bands and read-only refusal on every route group | 186 tests, pass |
| `npm run db:test` | Row-level security directly in SQL, without the API | Pass |
| `npm --prefix web run typecheck` | Screen types | Pass |
| `npm --prefix web test` | Screen logic: stage order and flags, money format, overdue wording, templates, CSV | 41 tests, pass |

Rules that only a screen can show (archive confirm, Do not email chip, read-only controls hidden, phone layout) have no automated check until browser tests exist (T-01). Until then `spec-verify` gives a manual check list for them.

## 7. Decisions (ADRs)
| ADR | Decision | Business ID | Alternatives | Reverse if |
|---|---|---|---|---|
| ADR-01 | Tenant isolation is enforced by Postgres row-level security under a non-login role `crm_app`, set per transaction, with composite `(tenant_id, id)` foreign keys | D-01, BR-01 | Filtering by tenant in application code only | Never for a shared database |
| ADR-02 | Server-side sessions in a table, token stored as a SHA-256 hash, HttpOnly SameSite=Lax cookie | BR-02 | JWTs | A second service must verify sessions |
| ADR-03 | Money is stored and summed as exact decimal in the database (`gig_money` view); the browser only formats | BR-40, D-10 | Sums in the browser | |
| ADR-04 | Agents use session login as a service-account user, not an API token | D-11 | Scoped API token | T-04 shows session login is unworkable |
| ADR-05 | SendGrid for one-to-one email, open and click tracking off | D-06, BR-31 | Gmail API; no sending | |
| ADR-06 | Google Calendar free/busy plus event write per band | D-07 | Availability table | |
| ADR-07 | One container serves the API and the built screens, and migrates on start under an advisory lock | D-13 | Separate web host | |

## 8. Technical gap register
Gaps the Business Spec does not answer, and known shortfalls against it. Default assumption stated for each.
| ID | Gap | Default assumption | Needs business decision? | Status |
|---|---|---|---|---|
| T-01 | No browser tests. The earlier plan named Playwright | Screen-only rules are checked by hand through `spec-verify` | No | Open |
| T-02 | `POST /api/session/tenant` and every other route trust a request with no `Origin` header. Needed for server-side agents, but it means the origin check protects browsers only | Accepted: cookies are SameSite=Lax and browsers always send `Origin` on a changing request | No | Open |
| T-03 | The import checks fans kept (1,274), merged groups (27), contacts copied (37), undated gigs (15), venues (129) and logins (15), but not the 82 gigs or 22 memberships in BR-46 | Add both to `src/cli/import.ts:EXPECTED` | No | Open |
| T-04 | `member` can send email and change payments, so BR-53 is not enforced by the API for an agent | No agent login until G-04 is decided | Yes (G-04) | Open |
| T-05 | Password reset and inviting users have no screens or routes; `npm run create-user` is the only way | As is until G-11 is decided | Yes (G-11) | Open |
| T-06 | `contact_role` is filled by the import only. No route adds, edits or removes a role, so BR-16 holds only for imported contacts | Add role editing to the contact drawer and API | No | Open |
| T-07 | The import's `--dry-run` writes nothing and `--yes` guards are not covered by a test | Add a test of the command's argument handling | No | Open |
| T-08 | Combined two-band view: `app.tenant_ids` accepts two ids, but no route or screen uses it | Not built until G-15 is decided | Yes (G-15) | Open |
| T-09 | No automated backup or restore drill is configured or documented (BR-54) | Use Railway's automated Postgres backups and do one restore into a scratch database before cutover | No | Open |
| T-10 | The 12-character password minimum is checked only in `create-user`, with no test | Add a test when password reset (T-05) adds a second place passwords are set | No | Open |

## Appendix A — Traceability
| ID | Where implemented | Verified by |
|---|---|---|
| BR-01 | 0001, 0007 row-level security; `src/db.ts:withTenant` | `db/tests/tenant_isolation.sql`; `test/api.test.ts` "tenant switching and isolation"; "another band" cases in every test file |
| BR-02 | `src/auth.ts:authenticate`; `POST /api/session/tenant` | `test/api.test.ts` "applies a role change on the very next request", "drops access when a member is removed" |
| BR-03 | `writes_allowed()` in RLS; `needWrite` guard; read-only notice in screens | "closed to read-only members" cases in each test file; screens: manual (T-01) |
| BR-04 | `is_admin()`; admin checks in `src/routes/email.ts`, `src/routes/calendar.ts` | `test/email.test.ts` "only an admin can change them"; `test/calendar.test.ts` "only an admin sets where confirmed gigs go" |
| BR-05 | `src/routes/auth.ts`, `src/passwords.ts`, login rate limit in `src/app.ts` | `test/api.test.ts` "answers the same for a wrong password…", "rate limits repeated login attempts" |
| BR-06 | `src/cli/create-user.ts` | None (T-10) |
| BR-07 | `gig` checks (0004); `src/routes/gigs.ts` PATCH | `test/gigs.test.ts` "keeps postponed only on confirmed gigs" |
| BR-08 | `logStageChange` in `src/routes/gigs.ts` | `test/gigs.test.ts` "moves a gig to a new stage and logs it in the history" |
| BR-09 | `src/routes/gigs.ts` PATCH | `test/gigs.test.ts` "records a lost reason and clears it…" |
| BR-10 | `archived_at`; archive confirm in `GigDrawer.tsx`; archived check in `src/routes/payments.ts` | `test/gigs.test.ts` "hides an archived gig"; `test/money.test.ts` "blocks changes to an archived gig"; confirm click: manual (T-01) |
| BR-11 | `web/src/stages.ts` | `web/src/stages.test.ts` |
| BR-12 | `web/src/stages.ts` | `web/src/stages.test.ts` |
| BR-13 | `gig` lead block (0004); `src/routes/gigs.ts` | `test/gigs.test.ts` "creates a gig with a lead block…", "updates lead fields…" |
| BR-14 | `gig.band_pitched` | As BR-13 |
| BR-15 | `contact_email_key` (0003) | `test/contacts.test.ts` "refuses a duplicate email in the same band but allows it in another" |
| BR-16 | `contact_role` (0004), `contact.tags` | `test/contacts.test.ts` "filters by tag"; roles: `test/import.test.ts` only (T-06) |
| BR-17 | `web/src/Contacts.tsx` | Manual (T-01) |
| BR-18 | `activity` checks (0005); `src/routes/activity.ts` | `test/contacts.test.ts` "only tasks have due dates", "a plain note cannot be completed" |
| BR-19 | `src/routes/activity.ts` | `test/contacts.test.ts` "puts a gig note on the gig contact log too" |
| BR-20 | `GET /api/followups`; `FollowUps.tsx`; `web/src/activity.ts` | `test/contacts.test.ts` "follow-ups"; `web/src/activity.test.ts` "due dates" |
| BR-21 | No sender or scheduler in `src/server.ts` | Code inspection |
| BR-22 | `template` unique (0005); `renderTemplate` | `test/contacts.test.ts` "refuses a repeated name"; `web/src/activity.test.ts` "renderTemplate" |
| BR-23 | `src/links.ts:tagUrl` | `test/links.unit.test.ts` |
| BR-24 | `src/links.ts:tagUrl` | `test/links.unit.test.ts` "adds the four parameters" |
| BR-25 | `src/routes/links.ts` | `test/links.test.ts` "tags a saved link, stores it, and notes it in the activity log" |
| BR-26 | `POST /api/links/:id/clicks`, `link_click.origin` | `test/links.test.ts` "records a click by hand and counts it" |
| BR-27 | `src/routes/email.ts`; sent-email lock in `src/routes/activity.ts` | `test/email.test.ts` "sends from the band address…", "the saved copy of a sent email cannot be edited" |
| BR-28 | `src/routes/email.ts` | `test/email.test.ts` "refuses a message with an unfilled merge field", "refuses a contact with no email, a bounced address…", "an unsubscribed person is only emailed after an explicit confirm" |
| BR-29 | Request id in `src/routes/email.ts` | `test/email.test.ts` "the same request never sends twice, even two at once" |
| BR-30 | `EMAIL_DAILY_CAP` | `test/email.test.ts` "stops a runaway at the daily cap" |
| BR-31 | `email_settings`; `src/email.ts:sendGridProvider` | `test/email.test.ts` "sending is refused until the band has set who mail comes from", "SendGrid adapter…tracking off", "refuses when no provider is configured" |
| BR-32 | `src/routes/public.ts`, `src/tokens.ts` | `test/subscribe.test.ts` "needs consent, a valid token, and drops robots quietly"; `test/tokens.unit.test.ts` "form token" |
| BR-33 | `public_subscribe` (0009) | `test/subscribe.test.ts` "answers the same whether or not…", "never puts back someone who unsubscribed" |
| BR-34 | `src/tokens.ts`, `public_set_subscription` | `test/subscribe.test.ts` "the unsubscribe link"; `test/tokens.unit.test.ts` "unsubscribe token" |
| BR-35 | `src/routes/subscribers.ts` | `test/subscribe.test.ts` "needs an email, and a note of where they agreed" |
| BR-36 | `GET /api/export/subscribers` | `test/subscribe.test.ts` "the subscriber export" |
| BR-37 | `src/calendar.ts` free/busy | `test/calendar.test.ts` "conflicts" |
| BR-38 | `src/calendar.ts` event sync | `test/calendar.test.ts` "events follow the gig" |
| BR-39 | `gig_calendar_problem`; sync outside the save | `test/calendar.test.ts` "a Google failure never blocks the gig…" |
| BR-40 | `payment` checks, `gig_money` (0012); `web/src/money.ts:validAmount` | `test/money.test.ts` "only accepts dollars and cents above zero" |
| BR-41 | `POST /api/gigs/:id/payments/plan` | `test/money.test.ts` "splits an odd fee so deposit and balance add up exactly" |
| BR-42 | `gig_money` | `test/money.test.ts` "moves unpaid, part paid, paid, and overpaid…", "shows a gap when payments do not match the fee" |
| BR-43 | `src/routes/payments.ts` | `test/money.test.ts` "locks a received payment from deletion…", "writes who got paid into the gig notes" |
| BR-44 | `GET /api/followups` | `test/money.test.ts` "follow-ups list unpaid payments with a due date, and played gigs still owing" |
| BR-45 | `askForTestimonial` | `test/money.test.ts` "testimonial reminder" |
| BR-46 | `src/import/plan.ts`; `src/cli/import.ts:EXPECTED` | `test/import.test.ts` "what is left out", "merges the same email…", "copies only the RockSolid fans…"; 82 gigs and 22 memberships not checked (T-03) |
| BR-47 | `src/import/rules.ts`; `import_mapping` seed | `test/import.test.ts` "maps statuses…", "gives a blank status New…" |
| BR-48 | `src/import/rules.ts` | `test/import.test.ts` "splits fees into number and text…"; `test/import.unit.test.ts` "fees" |
| BR-49 | `src/import/plan.ts` | `test/import.test.ts` "turns band members into logins, with viewers read-only, and skips inactive ones" |
| BR-50 | `src/cli/import.ts`; `src/import/load.ts` | `test/import.test.ts` "loads, and a second load adds nothing"; dry run and `--yes`: none (T-07) |
| BR-51 | `.gitignore` (`exports/`, `*.csv`, `import-report/`) | Code inspection |
| BR-52 | `created_by` on contact, gig, activity, links | `test/contacts.test.ts` "logs a call…with the author"; no service account yet |
| BR-53 | Not enforced (T-04) | None |
| BR-54 | Not built (T-09) | Plan step |
| BR-55 | Not built | Plan step (manual check list) |
| BR-56 | Not built | Plan step (manual check list) |
| CAP-01 | `src/routes/auth.ts` | `test/api.test.ts` "login" |
| CAP-02 | `src/cli/create-user.ts` | Manual |
| CAP-03 | Not built (T-05) | |
| CAP-04 | `POST /api/gigs` | `test/gigs.test.ts` "creating gigs" |
| CAP-05 | `GET` and `PATCH /api/gigs` | `test/gigs.test.ts` "the pipeline list", "moving and editing a gig" |
| CAP-06 | `PATCH /api/gigs/:id` (decision fields) | `test/gigs.test.ts` "updates lead fields…" |
| CAP-07 | `src/routes/contacts.ts` | `test/contacts.test.ts` "contacts" |
| CAP-08 | `src/routes/activity.ts` | `test/contacts.test.ts` "activity" |
| CAP-09 | `GET /api/followups` | `test/contacts.test.ts` "follow-ups" |
| CAP-10 | `src/routes/templates.ts` | `test/contacts.test.ts` "templates" |
| CAP-11 | `src/routes/links.ts` | `test/links.test.ts` |
| CAP-12 | `src/routes/email.ts` | `test/email.test.ts` |
| CAP-13 | `src/routes/public.ts` | `test/subscribe.test.ts` |
| CAP-14 | `PUT /api/contacts/:id/subscription` | `test/subscribe.test.ts` "changing consent by hand" |
| CAP-15 | `GET /api/export/subscribers` | `test/subscribe.test.ts` "the subscriber export" |
| CAP-16 | `src/routes/calendar.ts` | `test/calendar.test.ts` |
| CAP-17 | `src/routes/payments.ts` | `test/money.test.ts` |
| CAP-18 | `askForTestimonial` | `test/money.test.ts` "testimonial reminder" |
| CAP-19 | `src/import/`, `src/cli/import.ts` | `test/import.test.ts`, `test/import.unit.test.ts` |
| CAP-20 | `src/routes/venues.ts` | None |
| CAP-21 | Section "Agent access" | Not built |
| CAP-22 | Not built (T-08) | |
| CAP-23 | `Dockerfile`, `railway.json`, `src/cli/migrate.ts` | Not deployed yet |
| D-01 | No GW-GIG integration code exists; tenancy as BR-01 | Code inspection |
| D-02 | `db/seeds/001_tenants_and_import_rules.sql` | Code inspection |
| D-03 | `contact_email_key` is per tenant | As BR-15 |
| D-04 | `web/` React app, phone layout | Manual |
| D-05 | `--gigs-from` default 2024-11-05 in `src/cli/import.ts` | `test/import.test.ts` "undated and older gigs" |
| D-06 | ADR-05 | `test/email.test.ts` |
| D-07 | ADR-06 | `test/calendar.test.ts` |
| D-08 | `STAGES` in `src/routes/gigs.ts`; `gig.stage` check | `test/gigs.test.ts` |
| D-09 | `src/links.ts` | `test/links.unit.test.ts` |
| D-10 | ADR-03; no invoice or ledger tables | Code inspection |
| D-11 | ADR-04 | Not built |
| D-12 | `docs/plan.md` cutover steps | Plan step |
| D-13 | ADR-07 | Not deployed yet |
| G-01 | `gig.credits_spent` recorded, no rule | |
| G-02 | `link_click.origin = 'manual'` | |
| G-03 | Not built | |
| G-04 | T-04 | |
| G-05 | `created_by`, `created_at`, stage-change log | |
| G-06 | Venue picked in `NewGigDialog.tsx`, no screen | |
| G-07 | `gig.budget`, `gig.drive_miles`, `gig.event_type` | |
| G-08 | Nothing measured | |
| G-09 | Outside this repo | |
| G-10 | Per-address limit only | |
| G-11 | T-05 | |
| G-12 | `America/Los_Angeles` in `src/import/` | `test/import.unit.test.ts` "dates and times" |
| G-13 | As D-08 | |
| G-14 | As D-09 | |
| G-15 | T-08 | |
