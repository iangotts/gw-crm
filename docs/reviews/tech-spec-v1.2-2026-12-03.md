# spec-critique (second run): Tech Spec v1.2, 3 Dec 2026

Reviewer: fresh-context read-only reviewer (spec-reviewer instructions, run as a general-purpose agent). Brief: constitution, Tech Spec, Business Spec, code, decision log; lens for Tech Spec plus traceability claims against the code. Report verbatim below.

---

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | major | Tech Spec §4 "Retention, sessions and residency" (and Appendix A BR-15, BR-33). Code: `db/migrations/0003_contacts_venues.sql:46-47`, `db/migrations/0009_public_forms.sql:33-42` | BR-33 (a form never re-subscribes someone who unsubscribed, bounced or is suppressed). BR-15. Constitution 3.3 (a hidden decision with no D-/G- entry) | `WHERE email IS NOT NULL AND archived_at IS NULL;`. The email unique index and `public_subscribe` both skip archived contacts. So once an unsubscribed or bounced contact is archived, the public form creates a new subscribed contact for that address. The spec only says "Unsubscribed contacts are kept so they are never re-added", which is not true after archiving | Add a T- entry: `public_subscribe` and the send and consent checks must look at every contact with that email, archived ones included (or archiving must keep the consent block). Add a G- entry asking whether BR-15's "unique within a band" covers archived contacts. Correct the §4 retention sentence |
| 2 | major | Tech Spec §4 Security ("Login is limited to 10 tries a minute per address") and §4 "Limits of one process". Code: `src/app.ts:44` | BR-05 (10 tries a minute per IP address). BR-32 rate limits | `trustProxy: true, // behind Railway's proxy, so rate limits see the real address`. Trusting every hop means Fastify takes the leftmost `X-Forwarded-For` value as `req.ip`, and the client controls that value. A caller who changes the header on each request gets a fresh login and form limit every time. The spec does not mention proxy trust | State the proxy-trust setting in §4. Add a T- entry: trust only Railway's single hop (for example `trustProxy: 1`), plus a test that a forged `X-Forwarded-For` does not reset the login limit |
| 3 | major | Tech Spec §4 "Agent access", bullet "Everything the agent writes is attributed to the service account (`created_by`)". Appendix A BR-52 | BR-52 (everything an agent writes is attributed to it) | `created_by` exists only on contact, gig, activity and links (0003, 0004, 0005). No migration has `updated_by`, so the design gives no attribution when an agent edits an existing contact or gig, except stage changes | In the agent role design (T-04, plan step 8), say how agent updates are attributed: an `updated_by` column or an activity entry for each update. Alternatively, record the limit as a G- entry tied to G-05 and narrow the claim |
| 4 | minor | Tech Spec §3 CAP-17 row and Appendix A BR-41. Code: `src/routes/payments.ts` (plan route) | Constitution 3.3. These are hidden business decisions; BR-41 states neither rule | Test names: `'refuses without a fee, or when payments already exist'` and `'rejects a deposit percent outside 1 to 99'` | Record both rules as a G- entry with the as-built default for Ian to confirm, as was done for G-16, or list them under BR-41 as as-built |
| 5 | minor | Tech Spec Appendix A, BR-03 row | Constitution 2.2 (cover every authority ID). BR-03's exception: a read-only member can share their own calendar | The row cites `"closed to read-only members" cases in each test file`. That test name exists only in `test/gigs.test.ts`, `test/contacts.test.ts` and `test/subscribe.test.ts`. Nothing is named for the calendar exception. The only viewer share test expects 409 because the viewer is not connected | Name the enforcement for the exception: `PUT /api/calendar/share` with the tenant guard and the `calendar_share_own` policy. Add a test where a connected read-only member shares and gets 200, or mark it manual. Correct "each test file" |
| 6 | minor | Tech Spec §6 Verification, `npm test` row | Claim cannot be verified as written | The row says "read-only refusal on every route group". `POST /api/venues` appears in tests only at `test/gigs.test.ts:122` (an admin creating a venue). No test checks that a read-only member is refused there | Add a venues read-only case to the plan, or soften the claim and list the route groups that have no read-only test |

## Questions for the author
- T-20 / ADR-09 (per-contact tracking): what will each open store besides the time (IP address, user agent)? How long are opens kept? §4 retention covers contacts and sessions but not link opens or the stored bodies of sent emails.
- §4 retention: "kept until archived; nothing is deleted on a schedule". Is there any way to erase a contact's personal data on request? The Business Spec is silent, so this may need a G- entry rather than design.
- `liveGig` in `src/routes/payments.ts` reads `archived_at` without `FOR UPDATE` on the add, edit and delete paths. Is a payment change racing an archive acceptable under BR-10? Only the plan route locks the gig row.

## Checked and clean
- `python3 .spec/trace_check.py` passes: every BR, CAP, D and G ID in the authority is covered.
- Every quoted test name in Appendix A exists in `test/`, `web/src/*.test.ts` or `db/tests`.
- Test counts match the spec: 186 backend `it(` cases and 41 web cases.
- §5 API route table matches every route registered in `src/` (including `POST /api/login` in `src/routes/auth.ts`).
- `withSystem` callers are only `src/sessions.ts`, `src/cli/import.ts`, `src/cli/create-user.ts`, `src/import/load.ts`, `src/calendar.ts` and `src/db.ts`, as constitution 8.2 and §4 require.
- `src/server.ts` starts only the hourly session purge, so no sender runs (BR-21, constitution 8.6).
- These defects are described correctly against the code:
  - T-11: `num` uses `z.coerce.number()`.
  - T-13: `EMAIL_PROVIDER=log` is accepted in production.
  - T-16: `public_set_subscription` overwrites bounced and suppressed.
  - T-18: the event description adds `Contact: ${g.contact_name}`.
  - T-19: `latestPaidDate` allows at most 2 days ahead.
  - The sent-email lock is `AND delivery IS NULL`.
- Config defaults match the spec: login limit 10, `SESSION_DAYS` 14, `EMAIL_DAILY_CAP` 200, `COLLAPSED_COUNT` 8, `--gigs-from` 2024-11-05. T-03's list of `EXPECTED` keys is accurate.
- The import writes reports to `import-report/` by default. `.gitignore` covers `exports/`, `*.csv` and `import-report/` (BR-51).
- The CSV export guards against formula injection, holds only subscribed people, adds an unsubscribe link to each row, and refuses read-only members (BR-36).
- Follow-ups leave out finished to-dos and archived gigs (BR-20, BR-44).
- The origin check matches ADR-08.
- The agent role is correctly shown as not built, with no agent login (constitution 8.6).
- BR-54 to BR-56 have deferred reasons.
