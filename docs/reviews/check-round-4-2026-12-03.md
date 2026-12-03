# spec-critique (fourth run, check only): Business Spec v0.5, Tech Spec v1.4, UI Spec v1.4, plan revision e, 3 Dec 2026

Reviewer: fresh-context read-only reviewer (spec-reviewer instructions, run as a general-purpose agent). Brief: constitution, the three specs, plan, decision log, code, the three third-round reports, and the last commit's diff; check-only lens (previous findings resolved, no contradiction introduced, every open ID planned). Report verbatim below.

---

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | major | Business Spec G-30 (answer column); Tech Spec T-18 (Fix column); plan step A9 (Goal) | The last change set a new title rule in BR-38 v0.5 (band and event type, never the venue) but left the old rule in three places. Two of them clash with the authority, and A9 tells the builder to put the venue in the title. A9's verification checks only the client's name and the gig title, so it would not catch the venue. DL-022's "Affects IDs" leaves out T-18 and A9. Constitution 1.3 (fix the lower document). | plan A9: "build the title from band, event type and venue" | Change all three to: "the title is the band and event type ('Gig' when there is none); the venue goes only in the event's location". Add to A9's verification: the summary of a gig with a venue does not contain the venue name. Add T-18 to the Tech Spec v1.4 changelog line. |
| 2 | minor | Tech Spec §4 Agent access, bullet "The agent cannot write any other table, so nothing it changes goes unattributed" | BR-59 ("Every change it makes is attributed to it"). The claim must match the enforcement the spec names. Previous Tech finding 5 is only partly fixed. | The refusals listed cover payments, templates, link targets and `subscription`, and `writes_allowed()` is true for the agent. So `POST /api/venues` (`venue` has no `created_by` or `updated_by`), `POST /api/links` and `POST /api/links/:id/clicks` (`link_click` has no attribution column) stay open to the agent. | Add venues, outbound links and hand-recorded clicks to the agent refusals, in the server and in row-level security, and to the step 8 tests. Or give those tables attribution and drop the "cannot write any other table" sentence. |
| 3 | minor | Plan step 8, Goal and "Spec first" | The plan must agree with Tech Spec §4 v1.4 and BR-59 v0.5. | Step 8 says "`updated_by` on contact and gig", but Tech §4 now says `contact`, `gig` and `activity`. The Goal still lists only "send email, export, touch payments, the fee or the budget". It leaves out consent, archive, templates and saved links, which the verification already tests. | Change the spec-first text to "`updated_by` on contact, gig and activity". Add consent, archive, templates and saved links to the Goal. |
| 4 | minor | Plan step 0 ("G-31 and G-32 any time") and the "Not planned" table (G-32 row; "Closed gaps" row) | Business Spec v0.5 closed G-32 (DL-022). The plan still treats it as an open gap with a default. | Not planned: "G-32 email uniqueness among archived contacts \| Default: unique among contacts not archived…" | Remove G-32 from step 0. Move it into the "Closed gaps" row, with its work carried by A12 (T-21). |
| 5 | minor | Business Spec G-29 (question column) | Previous Business finding 8: v0.5 replaced "removal" with suspension in BR-02 and BR-58. | G-29: "can an admin suspend themselves, or remove the band's last admin?" | Change it to "suspend or demote the band's last admin", to match BR-58. |

## Questions for the author
- BR-20: "archived gigs are left out of every list". Does that also drop an unfinished to-do that belongs to an archived gig? The to-do query in `src/routes/activity.ts` (`a.kind = 'task' AND a.completed_at IS NULL`) has no gig filter, so such to-dos are listed today.
- BR-38: the venue now goes in the event's location (`src/calendar.ts:103` already sends `location: place`). For a private event the venue is often the client's home ("Smith residence"). Does the location count as "event text" that must not hold the client's name?

## Checked and clean
- `python3 .spec/trace_check.py` prints PASS (BR 62, CAP 23, D 13, G 32).
- Every open G-, T- and UI-OPEN- ID is in a plan step or under "Not planned":
  - G-01, 02, 03, 05, 06 (via CAP-20), 07, 08, 09, 10, 13, 15, 26, 27, 28, 29 and 31.
  - T-01, T-03 to T-29. New T-28 is in step 7 and T-29 in A2.
  - UI-OPEN-01 and 03 to 11.
- These claims about built code made in the last change match the code:
  - CAP-13 row: `public_set_subscription` has no archived filter (`0009_public_forms.sql`).
  - BR-20 v0.5 matches `/api/followups`:
    - Replies owed and gigs to chase exclude Played and Lost only, so Confirmed gigs stay in.
    - To-dos are listed whatever the gig's stage.
    - Payments exclude only Lost, and owed covers Played gigs.
  - BR-45 Tech row: `askForTestimonial` inner-joins the contact and runs on each move to Played, guarded by a text match. So a gig whose contact was added later gets its to-do on the next move to Played.
  - BR-38's venue in the location is already sent today.
- The new BR-57, BR-58 and BR-59 text matches across all three specs and the plan:
  - Reset emails use a system sender (Tech §5 `SYSTEM_FROM_EMAIL`; plan 9(c) and step 7 tests).
  - An admin can suspend or restore an agent but not change its role (Tech §4, CAP-02; UI S-21 "Suspend or Restore only"; step 7 tests).
  - Adding an email from the other band adds that login (Tech §5, UI S-21, step 7).
  - Names cannot be edited on the Users page (Tech §5 "never name"; UI S-21).
  - Send reset is hidden or refused on a suspended row (UI, Tech, step 7).
  - The agent's added refusals appear in Tech §4 and the step 8 verification.
- "Opted out" (BR-15, BR-28, BR-33, BR-35, BR-36, BR-62) is carried consistently into Tech T-21, the Appendix A rows for BR-28, BR-33, BR-35 and BR-36, the UI rows for BR-28, BR-33 and BR-35, and plan A12, with a test for each path.
- The Tech §4 planned SECURITY DEFINER functions keep `withSystem` inside the callers allowed by constitution 8.2. "Disable a login" is a named, gated owner-connection action, not app code.
- The changelog lines for Business Spec v0.5, Tech Spec v1.4, UI Spec v1.4 and plan revision e each name the IDs they touch. DL-022 records the accepted defaults with "what" and "affects".

## Previous findings

**business-spec-v0.4-2026-12-03.md**
1. Resolved. BR-20 limits the closed-gig exclusion to replies owed and gigs to follow up, lists to-dos whatever the gig's stage, and points payments to BR-44. It matches the code.
2. Resolved. A new term "opted out" is defined. BR-15, BR-28, BR-33, BR-35, BR-36 and BR-62 apply it, BR-35 and BR-28 have the hand-entered or new-contact test cases, and G-32 is closed (DL-022).
3. Resolved. BR-41 reads "fee greater than zero", refuses a 0.00 deposit or balance with a 0.01-at-1% test, and is marked "[confirmed: DL-021]". The code fix is T-29 in A2.
4. Resolved. BR-05, BR-30 and BR-40 say "[confirmed: G-16]". BR-32's limits are "[as built, confirm: G-10]", and G-10 now names them.
5. Resolved. The CAP-21 actor is "the Operator creates its login on the admin's written request". BR-58 lets an admin suspend and restore an agent.
6. Resolved. BR-38 falls back to "Gig". The old title rule is still in G-30: new finding 1.
7. Resolved. BR-20 reads "unfinished to-dos".
8. Resolved in BR-02 and BR-58. G-29 still says "remove": new finding 5.
- Questions:
  - Venue in the title: the venue moved to the location. Whether the location can name the client is still open (Questions).
  - Read-only sharers: answered in BR-61.
  - The agent and consent, archive and templates: answered in BR-59.
  - Reset for someone suspended in a band: answered in BR-58.
  - Testimonial after a contact is added: answered in BR-45.
  - The earlier Q3 (a Confirmed gig with a reply-by date): answered in BR-20 and DL-022.

**tech-spec-v1.3-2026-12-03.md**
1. Resolved. T-28 and the §4 bullet name the planned SECURITY DEFINER functions, and `withSystem` stays within constitution 8.2. The §5 rows are consistent.
2. Resolved. CAP-02 and §4 say the server refuses role `agent`, and the `membership` trigger refuses it unless the owner connection sets it.
3. Resolved. The CAP-13 row is corrected and matches `0009_public_forms.sql`.
4. Resolved. T-21 is widened to the send, consent and export checks through `address_opt_out`, in A12.
5. Partly resolved. `activity` gets `updated_by` and the refusals are widened, but venues, outbound links and clicks are still writable and unattributed: new finding 2.
6. Resolved. The §5 reset row states 5 requests a minute per IP, 3 emails an hour per login, that other sessions are deleted, and the system sender outside `EMAIL_DAILY_CAP`.
- Questions:
  - Reset sender and cap: answered.
  - Agent and consent: refused.
  - Empty title: "Gig".
  - Where suspension is held: `visible_tenants()` (CAP-02).

**ui-spec-v1.3-and-plan-d-2026-12-03.md**

UI Spec:
1. Resolved. Login gives the standard failed-login message at sign-in, and the suspended message only on an open session's next request. The BR-58 row is corrected.
2. Resolved. The Links bullet reads "Planned (step A3)", with today's behaviour (T-26).
3. Resolved. The BR-33 and BR-34 rows carry the A12 and A1 planned notes with today's behaviour.
4. Resolved. S-21 reads "Send password reset (hidden on a suspended row)".
5. Resolved. The pipeline flags read "booked, not postponed" and "or fee or fee note".
- Questions: "last sign-in" is dropped. The name edit is dropped (BR-58). Adding an email from the other band is defined. The reset sender is defined in BR-57 and Tech §5.

Plan:
1. Resolved. Step 7 lists BR-02 and BR-05, with an identical-answer test and a next-request role test.
2. Resolved. Step 8 has `create-user` accept `<band>:agent`, with a test.
3. Resolved. The named action "Disable a login" gives its exact SQL and its undo, and steps 9(e) and 10 use it.
4. Resolved. PD covers staging or production, and 9(d) names the target database and its undo.
5. Resolved. Step 13 records going live without steps 4 and 15 (DL-022).
- Questions: the reset sender is set in 9(c) (`SYSTEM_FROM_EMAIL`). Step 7 "Reaches production through PD after step 9 and before step 13".
