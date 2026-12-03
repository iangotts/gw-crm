# spec-critique (third run): Tech Spec v1.3, 3 Dec 2026

Reviewer: fresh-context read-only reviewer (spec-reviewer instructions, run as a general-purpose agent). Brief: constitution, Tech Spec, Business Spec, code, decision log, previous review; lens for Tech Spec plus resolution of the previous findings. Report verbatim below.

---

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | major | Tech Spec §5 rows "Users (planned…)" and "Password reset (planned…; no login)"; §4 bullets "Only sessions, migrations… use the owner connection" and "Public pages go through four more SECURITY DEFINER functions… They are the only way a request with no login touches tenant data" | Constitution 8.2: `withSystem` is allowed only in `src/sessions.ts`, `src/cli/`, `src/import/load.ts` and `src/calendar.ts`. CAP-02, CAP-03, BR-57, BR-58 | `db/migrations/0007_row_level_security.sql:53-54`: "New users are created by an admin tool running as the owner, not through the app role". `crm_app` has no INSERT on `app_user`, and can UPDATE only its own row. So `POST /api/users`, the forgot lookup by email and `POST /api/password/reset` (setting another person's `password_hash`) cannot run as `crm_app`. The spec does not name the mechanism. The planned `/l/:token` and reset routes also make the "only four" sentence untrue | Add a T- entry for step 7 that names the mechanism: narrow SECURITY DEFINER functions, like `auth_lookup`, for creating a login, looking up a reset and setting a password, or a constitution 8.2 amendment logged in the decision log. Update the §4 bullets so they list the planned functions for tracking and reset |
| 2 | minor | Tech Spec §4 "Agent access", bullet "the Users page never offers the agent role (BR-58)"; §3 CAP-02 row | BR-58 (only the Operator creates agent logins). §3 preamble ("the database is the one that holds when the others have a bug") | The only enforcement named is the screen. `membership_insert`/`membership_update` let any admin write any role value. Plan step 7 already tests "agent role not accepted on add", but the spec states no server or DB rule | Say in CAP-02 and §5 Users that `POST /api/users` and `PATCH /api/users/:id` refuse role `agent` in the server. Better still, also refuse it in the membership policy or a trigger, so only the owner connection can set `agent` |
| 3 | minor | Tech Spec §3 CAP-13 row | Traceability claim must match the code | Row says `public_subscribe` and `public_set_subscription` "both look only at contacts not archived". `0009_public_forms.sql:85` has no archived filter: `SELECT c.tenant_id INTO v_tenant FROM contact c WHERE c.id = p_contact;` | Correct the row: only `public_subscribe` (and the `contact_email_key` index) skip archived contacts. `public_set_subscription` works on any contact id, which is right for BR-34 |
| 4 | minor | Tech Spec T-21 and plan step A12 scope; Appendix A BR-28 | BR-28 ("refused when… the address bounced or is suppressed"). BR-62 / G-32 default ("an archived contact's consent still counts") | T-21 fixes only the form: "`public_subscribe` checks every contact with that email, archived included". Because `contact_email_key` skips archived rows, a person can add a new contact with an archived bounced or suppressed contact's address. The send check then looks only at the new contact and sends | Widen T-21, or add a T- entry: the email send check (`src/routes/email.ts`) also refuses when any contact with that address in the band, archived ones included, is bounced or suppressed. Or record in G-32 that BR-28 is per contact, not per address |
| 5 | minor | Tech Spec §4 "Agent access", bullet "a new `updated_by` column on `contact` and `gig`…"; Appendix A BR-52 | BR-59 ("Every change it makes is attributed to it"). BR-52 | `updated_by` is planned only for `contact` and `gig`. With `writes_allowed()` true, an agent can also PATCH `/api/activity/:id` (edit a note, tick a to-do), `PUT /api/contacts/:id/subscription`, templates, link targets and venues. None of those tables records who changed them (no migration has an `updated_by`) | List every table the agent role can update and give each one attribution (`updated_by`, or an activity entry). Or narrow the agent role's writes to contacts, gigs and activity creation, which is what BR-59 names, until G-26 adds more |
| 6 | minor | Tech Spec §5 "Password reset (planned…)" row; §4 Security | BR-57. Security lens: abuse of a route that needs no login and sends email | `POST /api/password/forgot` sends email with no login. The spec names no rate limit for it (§4 lists only login and the public forms), and `EMAIL_DAILY_CAP` counts per band, not per person. Ending other sessions on reset (G-27 default) is also not stated | State the per-IP limit for `/api/password/forgot` and `/api/password/reset`, plus any per-email limit (G-10). State that a successful reset deletes the person's other `session` rows (the G-27 default), or mark it as waiting on G-27 |

## Questions for the author
- Which sender and which provider settings does a password reset email use? `email_settings` are per band, and a login can belong to several bands or none. Does a reset email count against a band's `EMAIL_DAILY_CAP`?
- The agent design gives the agent role `writes_allowed()`, so it could change a contact's consent by hand (`PUT /api/contacts/:id/subscription`, BR-35). BR-59 does not name consent. Is that intended under the G-26 default, or should the subscription route refuse the agent role?
- BR-38 title rule: what is the event title when a gig has no event type and no venue? The spec says "or the band and event type when there is no venue".
- Per-band suspension (BR-05, BR-58): will it go in `visible_tenants()` and `auth_lookup`, so the database holds it, or only in `src/auth.ts:authenticate`? Plan step 7 defers the detail, but §3 CAP-01 and CAP-02 should name the place once it is decided.

## Checked and clean
- `python3 .spec/trace_check.py` prints PASS: 62 BR, 23 CAP, 13 D and 32 G IDs are covered, including BR-60 to BR-62, G-31 and G-32.
- Test counts are still 186 backend `it(` cases and 41 web cases.
- Every new or changed test name quoted in Appendix A exists:
  - BR-60: "ends the session on logout".
  - BR-61: "can also put the event on sharing members' calendars…".
  - BR-62: "shows detail with gigs, edits only the fields sent, and archives".
  - BR-41: three cases, including "splits an odd fee…".
  - BR-05: "stops a disabled user's existing session".
- These new or changed defect descriptions match the code:
  - T-22: `trustProxy: true` at `src/app.ts:44`.
  - T-23: `liveGig` reads with no `FOR UPDATE`; only the plan route locks the gig.
  - T-24: the export's `status` filter defaults to subscribed but accepts the other statuses.
  - T-25: `is_local` is only read, never written, by the contact routes.
  - T-26: the link insert takes a null contact through `COALESCE`.
  - T-18: the event summary is `${g.band}: ${g.title}`.
  - BR-61: `sendUpdates=none` is on every event write.
  - BR-41: rounding is `round(fee * $2 / 100, 2)` on numeric, which rounds half away from zero.
- `withSystem` callers are still only `src/sessions.ts`, `src/cli/import.ts`, `src/cli/create-user.ts`, `src/import/load.ts`, `src/calendar.ts` and `src/db.ts`.
- The v1.3 change log names the IDs it touches, and DL-021 records the decisions behind the v1.3 changes.
- §4 retention now covers sessions, contacts, sent emails, opens and erasure (G-31). The stored contents of an open match BR-26.
- §6 no longer claims read-only refusal on every route group; the untested cases go to T-27.
- The planned tracking route (`/l/:token`), the reset token design and the agent rules on fee and budget are consistent with BR-24, BR-25, BR-57 and BR-59.
- No new hidden business decision was found in the v1.3 additions apart from those raised above.

## Previous findings
1. Resolved in the spec, code fix still open. T-21 and G-32 were added, and the §4 retention sentence now says "today it does not (T-21)". The fix goes to plan step A12. Its scope leaves out sending: see new finding 4.
2. Resolved in the spec, code fix still open. §4 states `trustProxy: true` and its effect, and T-22 adds the one-hop fix with a forged-header test in plan step A13. The code is still `trustProxy: true`.
3. Partly resolved. §4 now plans `updated_by` on `contact` and `gig`, but other agent-writable tables have no attribution: see new finding 5.
4. Resolved. The deposit rules are now in Business Spec BR-41, marked [as built, confirm] (DL-021), and Tech Spec CAP-17 cites them.
5. Resolved. The Appendix A BR-03 row names the calendar exception's enforcement (tenant guard and `calendar_share_own`). It lists the three real test files instead of "each test file", and the missing test is T-27.
6. Resolved. §6 now reads "most route groups (venues and the read-only calendar exception are untested, T-27)".
