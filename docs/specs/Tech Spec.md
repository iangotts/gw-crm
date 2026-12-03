# GW-CRM — Tech Spec v1.4

Implements: Business Spec v0.5   ·   Status: Draft   ·   Owner: Ian

GW-CRM is a Node and TypeScript API over Postgres, with a React and Vite front end. Row-level security in the database keeps each band's data apart.

## Change log
| Version | Date | Change | IDs touched |
|---|---|---|---|
| 0.x | 10 Nov 2026 | Design document `docs/designs/tech-spec.md`, brought in line with the code after the 10 Nov drift report | None (no IDs then) |
| 1.0 | 3 Dec 2026 | Moved to `docs/specs/`. Put in the spec template: behaviour by capability, verification strategy, decisions, technical gap register and traceability to the Business Spec. Security section now names every `withSystem` caller (calendar token reads were missing). No behaviour changed | All |
| 1.1 | 3 Dec 2026 | Fixes from spec-critique (`docs/reviews/tech-spec-2026-12-03.md`): money section states payments only meet BR-40 today; sent-email lock and payment checks described where they really are; agent access held until G-04; retention and session defaults; one-process limit; BR-11 and CAP-20 traceability corrected; T-11 to T-17 added for defects found; ADR-08 for the Origin check (was T-02); deferred reasons for BR-54 to BR-56 | BR-10, BR-11, BR-24, BR-27, BR-30, BR-31, BR-40, BR-45, BR-54 to BR-56, CAP-20, G-16 to G-25 |
| 1.2 | 3 Dec 2026 | Follows Business Spec v0.3: agent role design (BR-59); password reset and Users page (BR-57, BR-58); per-contact tracking design (ADR-09, T-20); client name out of calendar events (T-18); paid-date limit removed (T-19) | CAP-02, CAP-03, CAP-11, CAP-21, BR-24, BR-26, BR-38, BR-43, BR-53, BR-57, BR-58, BR-59, D-09, D-11, G-26 to G-30 |
| 1.3 | 3 Dec 2026 | Fixes from the second spec-critique (`docs/reviews/tech-spec-v1.2-2026-12-03.md`) and Business Spec v0.4: proxy trust stated (T-22); archived contacts and consent (T-21); retention covers opens, sent emails and erasure (G-31); agent edits attributed with `updated_by`; planned routes and data for Users, password reset, agent role and tracking links; event title rule; members' calendars (BR-61); deposit rules; new T-21 to T-27; traceability for BR-60 to BR-62 | CAP-01, CAP-02, CAP-03, CAP-07, CAP-11, CAP-13, CAP-15, CAP-16, CAP-17, CAP-21, BR-03, BR-05, BR-15, BR-25, BR-26, BR-33, BR-36, BR-38, BR-41, BR-52, BR-58, BR-59, BR-60, BR-61, BR-62, G-30, G-31, G-32, T-18, T-21 to T-27 |
| 1.4 | 3 Dec 2026 | Fixes from the third spec-critique (`docs/reviews/tech-spec-v1.3-2026-12-03.md`) and Business Spec v0.5: planned SECURITY DEFINER functions for logins, reset and tracking (T-28); agent role refused by the server and a membership trigger; per-band suspension held in `visible_tenants()`; opted-out addresses checked across archived contacts for form, consent, export and send (T-21 widened); agent writes narrowed and attributed; reset rate limits, system sender and session end; event title band and event type; CAP-13 row corrected; zero deposit refused (T-29); title rule carried into T-18; agent also refused venues, links and recorded clicks | CAP-01, CAP-02, CAP-03, CAP-09, CAP-12, CAP-13, CAP-14, CAP-15, CAP-17, CAP-18, CAP-21, BR-02, BR-20, BR-28, BR-35, BR-36, BR-38, BR-41, BR-45, BR-57, BR-58, BR-59, BR-61, BR-62, G-32, T-18, T-21, T-28, T-29 |

## 1. Architecture overview

| Layer | Choice | Notes |
| --- | --- | --- |
| Database | Postgres 15 or later | Row-level security, composite foreign keys. 15 is the minimum because the schema uses `ON DELETE SET NULL (column)` |
| API | Node 20 or later (Node 22 in the container), Fastify 5, `pg`, `zod` | Server-side sessions, validation on every body |
| Web | React 18, Vite, TypeScript | In `web/`, served by the API from `web/dist` |
| Tests | Vitest | 186 backend cases in `test/` (need `DATABASE_URL`), 41 web cases in `web/src/*.test.ts`, and the SQL tenant isolation tests in `db/tests`. No browser tests yet |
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

Payment amounts are stored as `numeric(10,2)`. The database only checks `amount >= 0` (0004); the rule "matches `^\d{1,8}(\.\d{1,2})?$` and is greater than 0" is checked by the server and mirrored in the web app. The gig fee and budget do not meet BR-40 yet: the server reads them as JavaScript numbers (`src/routes/gigs.ts`, `num`), so they are not held to 2 decimals and pass through floating point (T-11). All sums and payment states (Unpaid, Part paid, Paid, Overpaid) are computed in the database in exact decimal by `gig_money`. The web app only formats them.

## 3. Behaviour by capability

Where each rule is enforced. "DB" means a constraint, a row-level security policy or a view in `db/migrations`; "server" means `src/`; "client" means `web/src/`. Where a rule is enforced in more than one place, the database is the one that holds when the others have a bug.

| CAP | Rules | Enforced where |
|---|---|---|
| CAP-01 | BR-01, BR-02, BR-05, BR-06, BR-60 | DB: row-level security on every tenant table, `visible_tenants()`, `auth_lookup(email)` (0001, 0002, 0007). Server: `src/auth.ts:authenticate` re-reads the role and `app_user.is_active` per request; `src/sessions.ts` (14-day sliding expiry, hourly purge); `src/db.ts:withTenant`; login rate limit in `src/app.ts`, keyed on `req.ip`, which depends on `trustProxy` (T-22); dummy hash for unknown users in `src/passwords.ts`; 12-character minimum in `src/cli/create-user.ts` |
| CAP-02 | BR-02, BR-04, BR-06, BR-58 | DB: only `is_admin()` can write `membership`. Server: `src/cli/create-user.ts` today. Planned (step 7, T-05, T-28): `membership.suspended_at`, checked in `visible_tenants()` so the database holds suspension; the Users routes in section 5; a trigger on `membership` that refuses the `agent` role unless the owner connection sets it and refuses to suspend or demote the band's last admin; the server refuses role `agent` on add and role change, and an admin's own suspension |
| CAP-03 | BR-06, BR-57 | Not built (T-05). Planned (step 7): `password_reset` table and the reset routes in section 5 |
| CAP-04 | BR-13, BR-14 | DB: lead block columns and checks on `gig` (0004). Server: `src/routes/gigs.ts` zod schema |
| CAP-05 | BR-03, BR-07, BR-08, BR-09, BR-10, BR-11, BR-12 | DB: stage and postponed checks on `gig`. Server: `src/routes/gigs.ts` PATCH (clears postponed and lost reason, logs stage change). Client: order and card flags in `web/src/stages.ts`; archive confirm in `GigDrawer.tsx` |
| CAP-06 | BR-13, BR-14 | DB and server as CAP-04 |
| CAP-07 | BR-15, BR-16, BR-17, BR-62 | DB: `contact_email_key` unique on (tenant, email) among contacts not archived (0003); `contact_role` (0004); `tags` array. Server: `src/routes/contacts.ts` maps 23505 to `email_exists`, archives on PATCH. Client: Do not email chip in `Contacts.tsx`; archive confirm in `ContactDrawer.tsx`. Roles cannot yet be added from the API (T-06); `is_local` is never written (T-25) |
| CAP-08 | BR-18, BR-19 | DB: activity kind check, only tasks carry due and completed (0005). Server: `src/routes/activity.ts` |
| CAP-09 | BR-20, BR-21, BR-44 | Server: `GET /api/followups`. Client: `FollowUps.tsx`, overdue wording in `web/src/activity.ts`. No scheduler or sender exists in the server, which runs only an hourly session purge |
| CAP-10 | BR-22 | DB: unique (tenant, name) on `template`. Client: `renderTemplate` in `web/src/activity.ts` |
| CAP-11 | BR-23, BR-24, BR-25, BR-26 | Server: `src/links.ts:tagUrl`, `src/routes/links.ts`. DB: `link_click.origin`. A link with no contact is still accepted today (T-26). Per-contact tokens and `/l/<token>`: not built (T-20) |
| CAP-12 | BR-17, BR-21, BR-27, BR-28, BR-29, BR-30, BR-31 | Server: `src/routes/email.ts`, `src/email.ts`; a sent email's body is locked only by the server's PATCH (`AND delivery IS NULL` in `src/routes/activity.ts`). DB: unique request id |
| CAP-13 | BR-32, BR-33, BR-34 | DB: SECURITY DEFINER `public_subscribe`, `public_set_subscription` (0009). `public_subscribe` (and the `contact_email_key` index) look only at contacts not archived (T-21); `public_set_subscription` works on any contact id, as BR-34 needs. Server: `src/routes/public.ts`, `src/tokens.ts`, per-route rate limits (5 sign-ups and 60 other requests a minute per IP, `src/app.ts`) |
| CAP-14 | BR-35 | Server: `PUT /api/contacts/:id/subscription` in `src/routes/subscribers.ts` |
| CAP-15 | BR-36 | Server: `GET /api/export/subscribers` (write guard), `src/csv.ts`. The route still accepts a `status` filter, so it can export unsubscribed, bounced or blocked people (T-24) |
| CAP-16 | BR-04, BR-37, BR-38, BR-39, BR-61 | Server: `src/calendar.ts`, `src/google.ts` (`sendUpdates=none`, so members added as guests get no email), `src/routes/calendar.ts`. DB: `calendar_share`, `calendar_settings.add_members`, `gig_calendar_problem` (0011) |
| CAP-17 | BR-10, BR-40, BR-41, BR-42, BR-43, BR-44 | DB: `payment.amount numeric(10,2) CHECK (amount >= 0)` (0004); `gig_money` view (0012); deposit rounded with `round(fee * pct / 100, 2)`. Server: `src/routes/payments.ts` (greater than 0, archived gig refused, plan needs a fee and no payments, 1 to 99 percent). Client: `web/src/money.ts:validAmount` mirrors the server rule. Fee and budget: T-11; archive race: T-23 |
| CAP-18 | BR-45 | Server: `askForTestimonial` in `src/routes/gigs.ts`. "Once" is found by matching the to-do's text (T-15) |
| CAP-19 | BR-46, BR-47, BR-48, BR-49, BR-50, BR-51 | Server: `src/import/plan.ts` (pure), `src/import/rules.ts`, `src/import/load.ts` (idempotent), `src/cli/import.ts` (`--dry-run`, `--yes`, `EXPECTED` counts). Repo: `.gitignore` |
| CAP-20 | BR-01 | Server: `src/routes/venues.ts` (list and add only) |
| CAP-21 | BR-52, BR-53, BR-59 | Section "Agent access". The agent role and `updated_by` are not built (T-04) |
| CAP-22 | | Not built (T-08) |
| CAP-23 | BR-54, BR-55, BR-56 | Deployment above. Backups and the switch are not built (`docs/plan.md`) |

## 4. Security, privacy, residency

- Every tenant table has `tenant_id`. Foreign keys are composite `(tenant_id, id)`, so a row cannot point into another band.
- Row-level security is on and forced. The app runs as the `crm_app` role (no login), set per transaction with `SET LOCAL ROLE`.
- Per transaction the API sets `app.user_id`, `app.tenant_ids` and `app.role`. Helper functions `writes_allowed()` and `is_admin()` enforce roles. Read-only members cannot write even if the API has a bug.
- Superusers bypass row-level security, so the app never runs requests as one. Only sessions, migrations, the seed, the import and `create-user` use the owner connection (`withSystem`), plus `src/calendar.ts` to read and mark a person's encrypted Google refresh token, which `crm_app` cannot read (DL-012).
- Login goes through the SECURITY DEFINER function `auth_lookup(email)`.
- Public pages go through four more SECURITY DEFINER functions: `public_tenant`, `public_subscribe`, `public_contact_info` and `public_set_subscription`. Today they are the only way a request with no login touches tenant data. Planned additions (T-28), each narrow, owned by the owner role and callable by `crm_app`: `link_open(token)` for tracking (step 15); `reset_request(email)`, `reset_lookup(token_hash)` and `reset_set_password(token_hash, hash)` for password reset; `admin_add_login(tenant, email, name, role)` for the Users page, which refuses role `agent` and checks the caller is an admin of that band. `withSystem` stays limited to the callers in constitution 8.2.
- Passwords use scrypt. Sessions are stored server-side as a SHA-256 token hash and sent in a SameSite=Lax, HttpOnly cookie. The role is read again on every request.
- Non-GET requests are checked against allowed origins. Login is limited to 10 tries a minute per IP address, and the public forms to 5 sign-ups and 60 other requests a minute. The IP address is `req.ip`. Fastify runs with `trustProxy: true`, which takes the left-most `X-Forwarded-For` value, so a caller can choose it and reset the limits (T-22). The fix trusts only Railway's one proxy hop.
- The subscribe form and unsubscribe links are signed with HMAC using `FORM_SECRET`. Unsubscribe links never expire. A form token is refused if it is under 3 seconds or over 2 hours old.
- Google refresh tokens are stored encrypted with AES-256-GCM using `CALENDAR_KEY`.
- Tests were mutation-checked: they fail if row-level security or the role switch is removed.

### Agent access (CAP-21, D-11)

Decided 3 Dec 2026 (DL-015): agents use a dedicated `agent` role (BR-59). It is not built yet (T-04), and no agent login is created until it is (constitution 8.6; creating a login is a gate under 8.10). The steps below are the intended design, not current practice.

Decided 10 Nov 2026: the Band Ops agents log in as a service-account user with a fixed role, not with an API token.

- The service account is an ordinary `app_user`, for example `agent-lead-triage@…`, created with `npm run create-user` and a membership in each band it works for. Its password (12 characters or more) is stored as a Paperclip secret for that agent only.
- The agent calls `POST /api/login`, keeps the `gwcrm_session` cookie, and calls `POST /api/session/tenant` to pick the band. When a call returns 401 because the session ended, it logs in again.
- Requests with no `Origin` header pass the origin check, so a server-side agent needs no entry in `ALLOWED_ORIGINS`.
- Everything the agent writes is attributed to the service account: `created_by` on new rows, and a new `updated_by` column on `contact`, `gig` and `activity`, set by the server on every change, so edits by the agent are attributed too (BR-59). The agent cannot write any other table, so nothing it changes goes unattributed.
- The Operator creates the agent login (`create-user` with role `agent`, a gated action); the Users page never offers the agent role, the server refuses it, and the `membership` trigger refuses it unless the owner connection sets it (BR-58). An admin can suspend and restore an agent.
- Role: a new membership role `agent`. In the database, `writes_allowed()` is true for it; the email send, test-send and export routes and every payment route, plus changes to `fee_quoted`, `fee_note`, `budget` and `archived_at`, the subscription route, templates, link targets, venues, links and hand-recorded clicks, refuse it in the server and, for payments, templates, link targets, `subscription`, `venue`, `outbound_link` and `link_click`, in row-level security. Extra rights for a named agent (G-26) are added to the role only after a spec change. `member` must not be used for an agent: it can send email.

### Retention, sessions and residency

- Sessions last `SESSION_DAYS` (default 14) from last use and are purged hourly.
- A subscribe form token is valid from 3 seconds to 2 hours after the form loads. Unsubscribe links never expire.
- Contacts, unsubscribed ones included, are kept, and archiving does not delete them; nothing is deleted on a schedule. An archived contact's consent status must still block the public form (BR-33); today it does not (T-21).
- Sent emails (body and recipient) and link opens are kept with the contact. A tracking open stores only its time and the link: no IP address or browser details (BR-26).
- Erasing a person's data on request is done by the Operator in the database (G-31); there is no route for it.
- Data lives in the Railway Postgres region chosen at set-up. No residency rule is stated in the Business Spec.

### Limits of one process (G-25)

The login and public-form rate limits, the per-gig calendar sync lock and the Google token cache are held in memory. They hold only while one server process runs. Run one replica on Railway; more than one would weaken BR-05 and could create duplicate calendar events (BR-38).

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
| Users (planned, step 7; admin only) | GET and POST /api/users, PATCH /api/users/:id (role, suspend, restore; never name), POST /api/users/:id/reset (refused for someone suspended in the band). Adding an email that has a login in the other band adds a membership to that login |
| Password reset (planned, step 7; no login) | POST /api/password/forgot, POST /api/password/reset. A reset token is 128 random bits, stored as a SHA-256 hash in `password_reset` with its expiry and use time. Both routes are limited to 5 requests a minute per IP, and at most 3 reset emails an hour go to one login. A successful reset deletes the person's other `session` rows (G-27 default). Reset emails use the system sender `SYSTEM_FROM_EMAIL` and are not counted in any band's `EMAIL_DAILY_CAP` |
| Tracking (planned, step 15; no login) | GET /l/:token |
| Public (no login) | GET /api/public/band/:slug, POST /api/public/band/:slug/subscribe, GET and POST /api/public/unsubscribe/:token, POST /api/public/resubscribe/:token |

### Email (CAP-12, D-06)

- Sending uses SendGrid when `SENDGRID_API_KEY` is set. Without a key, local work keeps mail in memory and production refuses to send. `EMAIL_PROVIDER=log` still selects the in-memory provider in production and records sends as sent (T-13).
- A person presses Send every time. The request id makes a send safe to retry, and the provider is called outside any database transaction.
- Unfilled placeholders, and bounced or suppressed addresses, are refused. An unsubscribed person needs an explicit confirm.
- At most `EMAIL_DAILY_CAP` (default 200) messages are sent per band in 24 hours. The count is read before the insert, so two sends at once can both pass the cap (T-14).
- Sent emails cannot be edited. Open and click tracking are off.

### Google Calendar (CAP-16, D-07)

- Each person connects their own calendar and chooses which of their calendars each band may check. The band sees only busy times.
- A gig that is Confirmed (and not postponed) or Played, not archived, and dated has an event in the band's chosen calendar. The event is updated when the gig changes and removed otherwise. Fees, notes and the client's name never go in it. Its title will be `<band>: <event type>` (`<band>: Gig` when there is no event type), never the gig title or the venue; the venue stays in the event's location; today the title is the gig title and the description names the contact (T-18).
- When the admin turns on `add_members`, members who share a calendar, read-only members included, are added to the event as guests. Events are written with `sendUpdates=none`, so no invitation email is sent (BR-61).
- Sync runs one gig at a time, skips unchanged events, and never fails a gig save. A problem is stored in `gig_calendar_problem` and shown on the gig.

### Tracking links (CAP-11, D-09)

Decided 3 Dec 2026 (DL-017), not built (T-20): every link is unique to a contact and every open is recorded.

- The address sent to the contact is `<PUBLIC_URL>/l/<token>`. The token is 128 random bits, stored on `outbound_link`, and maps to the contact, the gig if any, and the tagged destination.
- `GET /l/<token>` needs no login. Through a SECURITY DEFINER function, like the public forms, it records a `link_click` (origin `tracked`) and an activity entry "Opened <link name>" on the contact and gig, then redirects (302) to the destination with its UTM values. An unknown token shows a plain page and records nothing. The route is rate limited.
- The destination address still carries no contact identifier (BR-24); only GW-CRM can map the token to the person.
- A link needs a contact: built for a gig, it takes the gig's contact and is refused when there is none (BR-25, T-26).
- `link_click` stores the time, the link and the origin only.
- Links built before this change keep working as plain UTM addresses with manual clicks.

As built in phase 4 (to be replaced):

A tagged link is built on the server from a saved link or a one-off web address.

- Only http and https addresses are accepted.
- Any utm\_ value already on the address is replaced. Other parameters and the fragment are kept.
- Values are lower-cased and made link-safe.
- Source, medium, campaign and content are stored on the link record, and a note with the address is added to the activity log.
- The server adds no contact identifier to the address, so a visit shows which link worked, not who clicked. Campaign and content are free text typed by a person, so BR-24 also depends on what they type; the screen currently pre-fills the campaign from the gig title (T-12, G-20).
- Clicks are recorded by hand (origin manual).

## 6. Verification strategy

Commands, all listed in `.spec/config.json` under `verify.commands`. The backend and SQL tests need `DATABASE_URL` pointing at a scratch database the login owns.

| Command | What it proves | Count on 3 Dec 2026 |
|---|---|---|
| `npm run typecheck` | API types | Pass |
| `npm test` | API behaviour against a real Postgres, including isolation between bands and read-only refusal on most route groups (venues and the read-only calendar exception are untested, T-27) | 186 tests, pass |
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
| ADR-08 | Requests with no `Origin` header pass the origin check, so a server-side agent needs no allowed origin. The check protects browsers only | D-11 | Require an allow-listed origin on every changing request | A non-browser client other than an agent appears, or cookies stop being SameSite=Lax |
| ADR-09 | Opens are recorded by sending the contact through a GW-CRM redirect with a random token, not by an analytics tool or a pixel | D-09, BR-24, BR-26 | Contact id in the UTM values; third-party link tracker | Contacts or the law require consent before an open is recorded |

## 8. Technical gap register
Gaps the Business Spec does not answer, and known shortfalls against it. Default assumption stated for each.
| ID | Gap | Default assumption | Needs business decision? | Status |
|---|---|---|---|---|
| T-01 | No browser tests. The earlier plan named Playwright | Screen-only rules are checked by hand through `spec-verify` | No | Open |
| T-02 | Moved to ADR-08 (requests with no `Origin` header) | See ADR-08 | No | Closed |
| T-03 | The import checks fans kept (1,274), merged groups (27), contacts copied (37), undated gigs (15), venues (129) and logins (15), but not the 82 gigs or the 22 band memberships in BR-46 | Add both to `src/cli/import.ts:EXPECTED` | No | Open |
| T-04 | `member` can send email and change payments, so it cannot be used for agents | Decided: a dedicated `agent` role (BR-59), built in plan step 8 | No (answered, G-04) | Open |
| T-05 | Password reset and the Users page have no screens or routes; `npm run create-user` is the only way | Decided: self-service reset by email (BR-57) and an admin Users page (BR-58), built in plan step 7 | No (answered, G-11, G-17) | Open |
| T-06 | `contact_role` is filled by the import only. No route adds, edits or removes a role, so BR-16 holds only for imported contacts | Add role editing to the contact drawer and API | No | Open |
| T-07 | The import's `--dry-run` writes nothing and `--yes` guards are not covered by a test | Add a test of the command's argument handling | No | Open |
| T-08 | Combined two-band view: `app.tenant_ids` accepts two ids, but no route or screen uses it | Not built until G-15 is decided | Yes (G-15) | Open |
| T-09 | No automated backup or restore drill is configured or documented (BR-54) | Use Railway's automated Postgres backups and do one restore into a scratch database before cutover | No | Open |
| T-10 | The 12-character password minimum is checked only in `create-user`, with no test | Add a test when password reset (T-05) adds a second place passwords are set | No | Open |
| T-11 | Gig fee and budget are read as JavaScript numbers: no 2-decimal rule, floating point on the way in, and an archived gig's fee can still be changed (BR-40, BR-10) | Fix: validate as text with the money rule and refuse fee changes on archived gigs (plan step A2) | No | Open |
| T-12 | The link builder pre-fills the campaign from the gig title and its placeholder suggests a client surname (BR-24) | Fix: no pre-fill from the gig title, neutral placeholder (plan step A3) | No (answered, G-20) | Open |
| T-13 | `EMAIL_PROVIDER=log` is accepted in production and records sends as sent (BR-31) | Fix: refuse `log` when `NODE_ENV=production` (plan step A4) | No | Open |
| T-14 | The daily email cap is counted before insert under READ COMMITTED; concurrent sends can exceed it (BR-30) | Fix: take a per-band advisory lock around count and insert (plan step A7) | No | Open |
| T-15 | The testimonial to-do is found by its text; an edited to-do, or two Played saves at once, can give a second one (BR-45) | Accepted for now: low harm; revisit if duplicates are seen | No | Open |
| T-16 | Unsubscribe through the link overwrites a bounced or suppressed status, and undo then subscribes the person (BR-33, BR-34) | Fix in a new migration: leave bounced and suppressed unchanged (plan step A1) | No | Open |
| T-17 | An email row left at `delivery = 'sending'` if the process dies between insert and provider call counts against the cap, and a retry with the same request id returns it, so it is never sent | Accepted for now: the person sees it unsent in the log and can send a new message | No | Open |
| T-18 | The calendar event description says "Contact: <client name>" (`desiredEvent` in `src/calendar.ts`), and the title is the gig title, which may name the client; both against BR-38 | Fix: remove the contact line; the title is the band and event type ("Gig" when there is none), and the venue goes only in the location (plan step A9) | No (answered, G-30) | Open |
| T-19 | A payment's paid date is refused more than 2 days ahead (`latestPaidDate` in `src/routes/payments.ts`), against BR-43 | Fix: remove the limit; keep the import rule that imported payments are never future-dated (plan step A10) | No | Open |
| T-20 | Per-contact tracking (D-09, BR-24, BR-26) is not built: needs a token column, the public `/l/<token>` route, a SECURITY DEFINER function and a new `link_click` origin | Build in plan step 15 (migration) | No | Open |
| T-21 | `contact_email_key` and `public_subscribe` skip archived contacts, and the send, consent and export checks look only at the contact's own status. So once an unsubscribed, bounced or suppressed contact is archived, the form creates a new subscribed contact for that address, and a new contact with that address can be set to subscribed, exported and emailed (BR-28, BR-33, BR-35, BR-36, BR-62) | Fix: a function `address_opt_out(tenant, email)` (strongest status among every contact with that email, archived included), used by `public_subscribe` in a new migration and by the send, consent and export checks (plan step A12) | No (answered, G-32) | Open |
| T-22 | `trustProxy: true` in `src/app.ts` lets a caller set `req.ip` through `X-Forwarded-For` and reset the login and form rate limits (BR-05, BR-32) | Fix: trust one hop (`trustProxy: 1`) and test that a forged header does not reset the limit (plan step A13) | No | Open |
| T-23 | Payment add, edit and delete read `archived_at` without locking the gig, so a payment change racing an archive can slip through (BR-10) | Fix: `SELECT … FOR UPDATE` on the gig in `liveGig` (plan step A2) | No | Open |
| T-24 | `GET /api/export/subscribers` and the screen accept a `status` of unsubscribed, bounced or suppressed, against BR-36 | Fix: remove the filter; the export is subscribed only (plan step A11) | No | Open |
| T-25 | `is_local` is never written by the contact routes and not shown on any screen, though the export filters on it (CAP-07) | Fix: accept `is_local` in the contact PATCH and show it in the drawer (plan step A15) | No | Open |
| T-26 | A link built for a gig with no contact is accepted with no contact (`src/routes/links.ts`), against BR-25 | Fix: refuse it (plan step A3) | No | Open |
| T-27 | No test for the read-only calendar exception (a connected read-only member shares and gets 200, BR-03) or for read-only refusal on `POST /api/venues` | Add both tests (plan step A8) | No | Open |
| T-28 | The Users page and password reset need to create logins, find a person by email and set another person's password, which `crm_app` cannot do (0007) and constitution 8.2 does not allow through `withSystem` | Design: the narrow SECURITY DEFINER functions listed in section 4, each with its own SQL test (plan step 7); `link_open` likewise (step 15) | No | Open |
| T-29 | Planning a deposit does not refuse a deposit or balance that rounds to 0.00 (for example 0.01 at 1%), against BR-41 | Fix: refuse it in `POST /api/gigs/:id/payments/plan` (plan step A2) | No | Open |

## Appendix A — Traceability
| ID | Where implemented | Verified by |
|---|---|---|
| BR-01 | 0001, 0007 row-level security; `src/db.ts:withTenant` | `db/tests/tenant_isolation.sql`; `test/api.test.ts` "tenant switching and isolation"; "another band" cases in every test file |
| BR-02 | `src/auth.ts:authenticate`; `POST /api/session/tenant` | `test/api.test.ts` "applies a role change on the very next request", "drops access when a member is removed" |
| BR-03 | `writes_allowed()` in RLS; `needWrite` guard; calendar exception: `PUT /api/calendar/share` uses the tenant guard and the `calendar_share_own` policy; read-only notice on the Pipeline | "closed to read-only members" in `test/gigs.test.ts`, `test/contacts.test.ts`, `test/subscribe.test.ts`; calendar exception and venues: none yet (T-27); screens: manual (T-01) |
| BR-04 | `is_admin()`; admin checks in `src/routes/email.ts`, `src/routes/calendar.ts` | `test/email.test.ts` "only an admin can change them"; `test/calendar.test.ts` "only an admin sets where confirmed gigs go" |
| BR-05 | `src/routes/auth.ts`, `src/passwords.ts`, login rate limit in `src/app.ts`; `app_user.is_active`; proxy trust (T-22) | `test/api.test.ts` "answers the same for a wrong password…", "rate limits repeated login attempts", "stops a disabled user's existing session"; forged header: plan step A13 |
| BR-06 | `src/cli/create-user.ts` | None (T-10) |
| BR-07 | `gig` checks (0004); `src/routes/gigs.ts` PATCH | `test/gigs.test.ts` "keeps postponed only on confirmed gigs" |
| BR-08 | `logStageChange` in `src/routes/gigs.ts` | `test/gigs.test.ts` "moves a gig to a new stage and logs it in the history" |
| BR-09 | `src/routes/gigs.ts` PATCH | `test/gigs.test.ts` "records a lost reason and clears it…" |
| BR-10 | `archived_at`; archive confirm in `GigDrawer.tsx`; archived check in `src/routes/payments.ts` (not on fee edits, T-11) | `test/gigs.test.ts` "hides an archived gig"; `test/money.test.ts` "blocks changes to an archived gig"; confirm click: manual (T-01) |
| BR-11 | Order in `web/src/stages.ts`; latest 8 in `web/src/Pipeline.tsx` (`COLLAPSED_COUNT`) | `web/src/stages.test.ts` (order); latest 8: manual (T-01) |
| BR-12 | `web/src/stages.ts` | `web/src/stages.test.ts` |
| BR-13 | `gig` lead block (0004); `src/routes/gigs.ts` | `test/gigs.test.ts` "creates a gig with a lead block…", "updates lead fields…" |
| BR-14 | `gig.band_pitched` | As BR-13 |
| BR-15 | `contact_email_key` (0003), among contacts not archived (G-32) | `test/contacts.test.ts` "refuses a duplicate email in the same band but allows it in another" |
| BR-16 | `contact_role` (0004), `contact.tags` | `test/contacts.test.ts` "filters by tag"; roles: `test/import.test.ts` only (T-06) |
| BR-17 | `web/src/Contacts.tsx` | Manual (T-01) |
| BR-18 | `activity` checks (0005); `src/routes/activity.ts` | `test/contacts.test.ts` "only tasks have due dates", "a plain note cannot be completed" |
| BR-19 | `src/routes/activity.ts` | `test/contacts.test.ts` "puts a gig note on the gig contact log too" |
| BR-20 | `GET /api/followups`; `FollowUps.tsx`; `web/src/activity.ts` | `test/contacts.test.ts` "follow-ups"; `web/src/activity.test.ts` "due dates" |
| BR-21 | No sender or scheduler in `src/server.ts` | Code inspection |
| BR-22 | `template` unique (0005); `renderTemplate` | `test/contacts.test.ts` "refuses a repeated name"; `web/src/activity.test.ts` "renderTemplate" |
| BR-23 | `src/links.ts:tagUrl` | `test/links.unit.test.ts` |
| BR-24 | As built: `src/links.ts:tagUrl` adds no contact identifier. Token links: not built (T-20); campaign pre-fill from the gig title: T-12 | Code inspection; token tests come with plan step 15 |
| BR-25 | `src/routes/links.ts`; no-contact refusal not built (T-26) | `test/links.test.ts` "tags a saved link, stores it, and notes it in the activity log"; refusal: plan step A3 |
| BR-26 | Not built (T-20). As built: clicks recorded by hand, `POST /api/links/:id/clicks` | `test/links.test.ts` "records a click by hand and counts it" (old behaviour) |
| BR-27 | `src/routes/email.ts`; sent-email lock in the server's PATCH in `src/routes/activity.ts` (no database lock) | `test/email.test.ts` "sends from the band address…", "the saved copy of a sent email cannot be edited" |
| BR-28 | `src/routes/email.ts` | `test/email.test.ts` "refuses a message with an unfilled merge field", "refuses a contact with no email, a bounced address…", "an unsubscribed person is only emailed after an explicit confirm"; opt-out through an archived contact: not built (T-21, plan step A12) |
| BR-29 | Request id in `src/routes/email.ts` | `test/email.test.ts` "the same request never sends twice, even two at once" |
| BR-30 | `EMAIL_DAILY_CAP` | `test/email.test.ts` "stops a runaway at the daily cap" |
| BR-31 | `email_settings`; `src/email.ts:sendGridProvider` | `test/email.test.ts` "sending is refused until the band has set who mail comes from", "SendGrid adapter…tracking off", "refuses when no provider is configured" |
| BR-32 | `src/routes/public.ts`, `src/tokens.ts` | `test/subscribe.test.ts` "needs consent, a valid token, and drops robots quietly"; `test/tokens.unit.test.ts` "form token" |
| BR-33 | `public_subscribe` (0009); archived contacts not checked (T-21) | `test/subscribe.test.ts` "answers the same whether or not…", "never puts back someone who unsubscribed"; archived case: plan step A12 |
| BR-34 | `src/tokens.ts`, `public_set_subscription` | `test/subscribe.test.ts` "the unsubscribe link"; `test/tokens.unit.test.ts` "unsubscribe token" |
| BR-35 | `src/routes/subscribers.ts` | `test/subscribe.test.ts` "needs an email, and a note of where they agreed"; opt-out through another contact: not built (T-21, plan step A12) |
| BR-36 | `GET /api/export/subscribers`; `status` filter still accepted (T-24); opted-out addresses through archived contacts not checked (T-21) | `test/subscribe.test.ts` "the subscriber export"; status refusal: plan step A11 |
| BR-37 | `src/calendar.ts` free/busy | `test/calendar.test.ts` "conflicts" |
| BR-38 | `src/calendar.ts` event sync; client name in the description and gig title as event title (T-18) | `test/calendar.test.ts` "events follow the gig"; no-client-name test: plan step A9 |
| BR-39 | `gig_calendar_problem`; sync outside the save | `test/calendar.test.ts` "a Google failure never blocks the gig…" |
| BR-40 | Payments: `numeric(10,2)` (0004), server rule in `src/routes/payments.ts`, `gig_money` (0012), `web/src/money.ts:validAmount`. Fee and budget: not met (T-11) | `test/money.test.ts` "only accepts dollars and cents above zero" (payments only) |
| BR-41 | `POST /api/gigs/:id/payments/plan` | `test/money.test.ts` "splits an odd fee so deposit and balance add up exactly", "refuses without a fee, or when payments already exist", "rejects a deposit percent outside 1 to 99"; zero deposit or balance: not built (T-29, plan step A2) |
| BR-42 | `gig_money` | `test/money.test.ts` "moves unpaid, part paid, paid, and overpaid…", "shows a gap when payments do not match the fee" |
| BR-43 | `src/routes/payments.ts`; paid date limited to 2 days ahead (T-19) | `test/money.test.ts` "locks a received payment from deletion…", "writes who got paid into the gig notes" |
| BR-44 | `GET /api/followups` | `test/money.test.ts` "follow-ups list unpaid payments with a due date, and played gigs still owing" |
| BR-45 | `askForTestimonial` (text match, T-15; joins the contact, so a gig with no contact gets none until one is added) | `test/money.test.ts` "testimonial reminder" |
| BR-46 | `src/import/plan.ts`; `src/cli/import.ts:EXPECTED` | `test/import.test.ts` "what is left out", "merges the same email…", "copies only the RockSolid fans…"; 82 gigs and 22 memberships not checked (T-03) |
| BR-47 | `src/import/rules.ts`; `import_mapping` seed | `test/import.test.ts` "maps statuses…", "gives a blank status New…" |
| BR-48 | `src/import/rules.ts` | `test/import.test.ts` "splits fees into number and text…"; `test/import.unit.test.ts` "fees" |
| BR-49 | `src/import/plan.ts` | `test/import.test.ts` "turns band members into logins, with viewers read-only, and skips inactive ones" |
| BR-50 | `src/cli/import.ts`; `src/import/load.ts` | `test/import.test.ts` "loads, and a second load adds nothing"; dry run and `--yes`: none (T-07) |
| BR-51 | `.gitignore` (`exports/`, `*.csv`, `import-report/`) | Code inspection |
| BR-52 | `created_by` on contact, gig, activity, links; `updated_by` planned (step 8) | `test/contacts.test.ts` "logs a call…with the author"; no service account yet |
| BR-53 | Not enforced until the agent role exists (T-04) | Plan step 8 |
| BR-54 | Deferred: nothing is deployed yet (T-09) | Plan step 6 |
| BR-55 | Deferred: cutover is a one-day manual procedure, not code | Plan step 13 (check list in `docs/reviews/`) |
| BR-56 | Deferred: a decision by Ian, not code | Plan step 14 (written record in `docs/reviews/`) |
| BR-57 | Not built (T-05) | Plan step 7 |
| BR-58 | Not built (T-05); `create-user` adds or updates only | Plan step 7 |
| BR-59 | Not built (T-04) | Plan step 8 |
| BR-60 | `src/sessions.ts` (`SESSION_DAYS`, sliding), hourly purge in `src/server.ts` | `test/api.test.ts` "ends the session on logout"; 14-day expiry: none (manual) |
| BR-61 | `calendar_settings.add_members`; `src/calendar.ts` attendees; `src/google.ts` `sendUpdates=none` | `test/calendar.test.ts` "can also put the event on sharing members' calendars with no invitation email, and it is not their conflict" |
| BR-62 | `src/routes/contacts.ts` PATCH archive; `ContactDrawer.tsx` second click | `test/contacts.test.ts` "shows detail with gigs, edits only the fields sent, and archives"; confirm: manual (T-01) |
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
| CAP-20 | `src/routes/venues.ts` | `test/gigs.test.ts` "joins the contact and venue names for the card" (creates a venue with `POST /api/venues`) |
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
| D-09 | ADR-09; not built (T-20). Phase 4 UTM links in `src/links.ts` until then | Plan step 15 |
| D-10 | ADR-03; no invoice or ledger tables | Code inspection |
| D-11 | ADR-04; agent role not built (T-04) | Plan step 8 |
| D-12 | `docs/plan.md` cutover steps | Plan step |
| D-13 | ADR-07 | Not deployed yet |
| G-01 | `gig.credits_spent` recorded, no rule | |
| G-02 | `link_click.origin = 'manual'` | |
| G-03 | Not built | |
| G-04 | T-04; agent role (BR-59) | |
| G-05 | `created_by`, `created_at`, stage-change log | |
| G-06 | Venue picked in `NewGigDialog.tsx`, no screen | |
| G-07 | `gig.budget`, `gig.drive_miles`, `gig.event_type` | |
| G-08 | Nothing measured | |
| G-09 | Outside this repo | |
| G-10 | Per-address limit only | |
| G-11 | T-05; BR-57 | |
| G-12 | `America/Los_Angeles` in `src/import/` | `test/import.unit.test.ts` "dates and times" |
| G-13 | Stages in `STAGES` (`src/routes/gigs.ts`) and the `gig.stage` check; revision waits for Ian's list | |
| G-14 | T-20; ADR-09 | |
| G-15 | T-08 | |
| G-16 | Values listed in the Business Spec, as built | |
| G-17 | T-05; BR-58 | |
| G-18 | `src/cli/import.ts` prints DIFF lines for the import report | |
| G-19 | `calendar_settings.add_members` (0011); client name removal: T-18 | `test/calendar.test.ts` "can also put the event on sharing members…" |
| G-20 | T-12 | |
| G-21 | `PUT /api/calendar/share` uses the tenant guard, not the write guard | |
| G-22 | `web/src/styles.css` hides the Calendar button on phones | |
| G-23 | T-19 | `test/money.test.ts` "refuses a paid date well in the future" |
| G-24 | `src/import/plan.ts` | `test/import.test.ts` "makes a contact from the gig booking details when nobody is linked" |
| G-25 | Section 4, "Limits of one process" | |
| G-26 | Agent role design in section 4 | |
| G-27 | Not built (T-05) | |
| G-28 | Not built (T-20) | |
| G-29 | Not built (T-05) | |
| G-30 | Closed: title rule in BR-38; fix in T-18 | |
| G-31 | Section 4 retention: Operator erases in the database | |
| G-32 | Closed: `contact_email_key` stays partial (0003); opt-out by address in T-21 | |
