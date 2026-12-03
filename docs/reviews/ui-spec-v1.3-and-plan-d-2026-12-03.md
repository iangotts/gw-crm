# spec-critique (third run): UI Spec v1.3 and plan revision d, 3 Dec 2026

Reviewer: fresh-context read-only reviewer (spec-reviewer instructions, run as a general-purpose agent). Brief: constitution, Business Spec, UI Spec with the screen code; plan with Tech Spec gap register and UI-OPEN entries; previous review; UI and plan lenses plus resolution of the previous findings. Report verbatim below.

---

# Report 1: UI Spec

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | major | UI Spec §3 Login, line 150 ("A suspended person signing in … sees Login with 'Your access to this band has been suspended'"), and Appendix A BR-58 row ("suspended message at sign-in") | BR-05: a failed login gives the same answer for a wrong password, an unknown email and a suspended login. Also contradicts the spec's own BR-05 row ("One message for every failed login") and BR-57's same-answer intent | Line 150 gives a suspended login its own message when signing in, which tells a caller the account exists | At sign-in, a suspended login gets the standard failed-login message. Keep the "suspended" message only for a session that is already open, on its next request in that band (BR-58). Correct the BR-58 appendix row to match |
| 2 | minor | §3 Links, line 167 ("A gig with no contact cannot have a link, and the builder says 'Add a contact to this gig first' (BR-25)") | Lens: claims about built screens must match the code | `LinkBuilder.tsx` does not contain that text. The gig drawer passes only `gigId` (`GigDrawer.tsx:300`), and T-26 records that the server accepts such a link | Mark the sentence "(planned, step A3)", as the BR-25 appendix row already does |
| 3 | minor | Appendix A BR-33 row (line 254) and BR-34 row (line 255) | Lens: claims must match the code. The spec does this for BR-36 and BR-38 but not here | BR-34 row: "Confirm and undo on the unsubscribe page". It omits T-16 (the link overwrites bounced and suppressed today, A1). The BR-33 row omits T-21 (an archived unsubscribed contact can be re-subscribed today, A12) | Add "Planned (step A1)" and "Planned (step A12)" notes, with today's behaviour, as the BR-36 row does |
| 4 | minor | S-21 Actions (line 155) | Lens: blocked states. BR-57 ("nothing is sent to … a suspended login") | "Send password reset" is offered on every row except an agent's. The spec does not say what happens on a suspended row: hidden, disabled, or a message | Say that Send password reset is hidden on a suspended row (or show the message the admin sees), in line with BR-57 |
| 5 | minor | §3 Pipeline flags, line 98 | BR-12 says "booked, not postponed" for Played?, and "fee or fee note" for Missing details | The spec says "Played? on a booked gig whose date has passed" and "no date, start time, contact or fee". The code follows BR-12: `stages.ts:108` `!g.postponed`, and `stages.ts:110` `(!g.fee_quoted && !g.fee_note)` | Reword to "Played? on a booked, not postponed gig whose date has passed", and "…contact, or fee or fee note" |

## Questions for the author
- S-21 lists a "last sign-in" column. No spec or data model defines it, and sessions are purged after expiry (`session.last_seen_at`, `src/sessions.ts`). Where does the value come from? If it is not needed, drop it.
- S-21 "Edit (name …)": a login's name belongs to `app_user` and is shared across bands. Can one band's admin rename a person who is also in the other band?
- S-21 Add user, when the email already has a login in the other band: does it add a membership to the existing login, or refuse? Only "That email already has a login in this band" is defined.
- The S-22 reset email: which sender address does it use? BR-31's sender is set per band, and a login can belong to two bands.

## Previous findings
1. Resolved. Line 136 and UI-OPEN-08 record the BR-36 breach, the BR-36 row (line 257) says "Planned (step A11)", and T-24 and A11 exist.
2. Resolved. The BR-24 row (line 245) and BR-38 row (line 259) state today's behaviour and mark the fix as planned.
3. Resolved. Line 168 gives the D-09 wording as planned and marks today's wording for replacement in step 15.
4. Resolved. Line 107 and UI-OPEN-09 record it, and plan step A14 fixes it.
5. Resolved. Line 163 and UI-OPEN-10 record it, and T-25 and A15 fix it.
6. Resolved. Lines 149-150 and 155 now define the S-22 and S-21 states. The sign-in message added in line 150 introduces new finding 1.
7. Resolved. The Blocked row (line 62) and UI-OPEN-11 cover it.
8. Resolved. Line 142 defines S-17 for bounced and blocked addresses (A1).
9. Resolved. Line 112 and the BR-42 row include No fee.
10. Resolved. Line 118 states the message and its removal in A10.
11. Resolved. Line 165 has "Open gig". Line 163's order (Activity, Email consent, Links, Details) matches `ContactDrawer.tsx:198-226`.
12. Resolved. Contact archive is covered by BR-62, line 163 and the BR-62 row.
13. Resolved. Line 25 and the BR-59 row say agents see send, export and money controls hidden.
- Previous questions: Users is computer only (line 154, DL-021). The roles line is clarified in the v1.3 changelog. The invitation wording is fixed in line 123, which matches `CalendarDialog.tsx:164` and `sendUpdates=none` in `src/google.ts`.

## Checked and clean
- `python3 .spec/trace_check.py` prints PASS (BR 62, CAP 23, D 13, G 32). BR-60 to BR-62 have appendix rows.
- Code claims checked and found to match: the Who options Unsubscribed, Bounced and Blocked (`Subscribers.tsx:111-114`); the Local filter labels; "Open gig" (`FollowUps.tsx:121`); the `paid_in_future` message (`api.ts:65`); No fee (`money.ts:14`); the login help text (`Login.tsx:48`); the link builder pre-filling the campaign (`LinkBuilder.tsx:27`) and its current wording (line 158); the contact's archive confirm; static contact and venue in the gig drawer (`GigDrawer.tsx:215,225`); Send disabled when `can_send` is false with no reason (`EmailComposer.tsx:66`); a 401 returning to Login (`api.ts:28`, BR-60); the calendar description still naming the contact (`src/calendar.ts:102-103`, T-18).
- Every CAP has a screen or a stated reason (CAP-19, 21, 22, 23). The UI-OPEN entries 01 to 11 each have a default and a status. Dead ends: the archived gig (UI-OPEN-07), the archived contact (BR-62, Operator restore) and the gig contact (UI-OPEN-09) are all recorded.
- The S-22 states cover a short password, an expired or used link, success, other sessions signed out and a suspended reset request (BR-06, BR-57, G-27). S-21 covers no self-suspend and the last-admin lock (G-29), and does not offer the agent role on add (BR-58).

# Report 2: Plan

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | minor | Step 7, IDs and Verification | BR-05 (a suspended login gets the same failed-login answer) and BR-02 (a role change takes effect on the next request). Lens: every BR is covered by a step that can satisfy it | Verification says only "a person suspended in every band cannot sign in". Suspension does not exist before step 7, so step 1 cannot verify this part of BR-05 | Add BR-05 and BR-02 to step 7. Add tests: a suspended login's login answer is identical to a wrong password's, and a role change applies on the next request |
| 2 | minor | Step 8 Goal and Verification; step 10 | Tech Spec §4 Agent access ("`create-user` with role `agent`, a gated action"), BR-58 | `src/cli/create-user.ts:34` accepts only `['admin', 'member', 'read_only']`. Step 8 does not extend it, but step 10 needs it | Add to step 8: `create-user` accepts `slug:agent`, and a test that it creates an agent membership |
| 3 | minor | Step 9(e) "undo: disable the login" and step 10 "Yes (disable the user)" | Plan header ("the exact action and how to undo it"), constitution 8.10 (disabling a login is gated) | No command disables a login. `create-user.ts:51` sets `is_active = true`, and step 7's suspend is per band and done by an admin | Name the undo exactly: for example, the Operator runs `UPDATE app_user SET is_active = false WHERE email = …` against production (gated), or a step 7 suspend in every band |
| 4 | minor | Step 9 Goal ("staging first, then production") and the PD paragraph | Constitution 8.10 ("deploying to Railway") and the plan header | PD covers "the Railway production service" only. No action (a) to (f) names the staging deploy. Action (d) `migrate.js --seed` names no environment and no undo | Add a named gated staging-deploy action, or widen PD to "staging or production". Give (d) its target database and its undo |
| 5 | minor | Step 13 "Depends on" (6, 7, 9, 11, 12); steps 4 and 15 | Constitution 4.4 (an assumption that changes user-visible behaviour), BR-16, BR-24, BR-26 | Neither step 4 (roles) nor step 15 (per-contact links) is a dependency of cutover, so go-live may ship with BR-16, BR-24 and BR-26 unmet. Unlike A9 (B12, DL-021), no decision records this | Either add 4 and 15 to step 13's dependencies, or log Ian's decision to go live without them and cite it in step 13 |

## Questions for the author
- Step 13(e) relies on reset emails. Which sender sends them (BR-31's sender is per band)? Does that need its own gated SendGrid set-up in step 9(c)?
- Step 9 lists no dependency on 7, 8 or 15, so their migrations reach production through later PD runs. Is the intended order 9, then 7 (through PD), then 13? If so, say it in step 7.

## Previous findings
1. Resolved. PD is named (line 39), step 9(f) deploys through PD, and A1, A2, A7?, A12, 7, 8 and 15 say "production: PD". Correction: A7 has no migration; the steps that reference PD are A1, A2, A12, 7, 8 and 15.
2. Resolved. Step 13 depends on 7, and action (e) covers the imported logins' passwords (BR-49).
3. Resolved. Step 9 depends on "A1 to A16", which includes A9 and A10.
4. Resolved. Steps 7 and 8 have "Spec first" text naming the Tech Spec sections.
5. Resolved. Step 16 has moved to "Not planned" with the trigger for writing it (line 90).
6. Resolved. A11 (BR-36), A14 (gig contact and venue) and A15 (local flag) exist, and cutover follows through step 9.
7. Resolved. Step 13 names each action with its command, target and undo, including `npm run import -- --dir exports/<date> --yes` with a production `DATABASE_URL` and a backup first.
8. Resolved. A6 has a conditional "Spec first" for restore, A9 changes the title, and step 0 lists UI-OPEN-07.
9. Resolved. Line 93 lists the closed gaps.
- Previous questions: the repeat restore moved to step 14. Step 5's ordering was left as it is (DL-021 summary).

## Checked and clean
- BR-01 to BR-62 each appear in a step: step 1 covers BR-01 to 05, 07 to 45, 47 to 49, 51 and 60 to 62. Then BR-06 (A8, 7), BR-46 (2, 12), BR-50 (3, 12), BR-52 and BR-53 (8, 10), BR-54 (6, 14), BR-55 (13), BR-56 (14), BR-57 and BR-58 (7), BR-59 (8). BR-45's no-contact rule holds in code: an inner join on contact (`src/routes/gigs.ts:245`).
- Open T-01, T-03 to T-07, T-09 to T-14, T-16 and T-18 to T-27 each map to a step. T-08, T-15 and T-17 are under "Not planned", and T-02 is ADR-08.
- UI-OPEN-01, 02 and 04 to 11 are in steps (4, 7, A5, A6, A11, A14, A15, A16). UI-OPEN-03 is under "Not planned".
- Open G IDs: G-03 (0, 13, 14), G-09 (11), G-18 (12), G-26 (0, 8), G-27 and G-29 (0, 7), G-28 (0, 15). G-01, 02, 05, 06 (via CAP-20), 07, 08, 10, 13, 15, 31 and 32 are under "Not planned" with reasons.
- Every step has a verification defined. Step 1's "five verify.commands" matches `.spec/config.json`. Dependencies are workable: 6 after 9, 10 after 8 and 9, 12 after 2 and 3, 13 after 6, 7, 9, 11 and 12, 14 after 13, 15 after A3.
- HUMAN GATE appears on step 0 (approval), step 6 (spend), every action in step 9 (including the `FORM_SECRET` no-rotate rule), step 10 (agent credentials), 11, every action in 13, and 14. Migrations append only, and undo is by a further migration (8.9).
- Spec-first text is present where the spec is not yet final (4, 7, 8, A6). A11 to A16 implement text already in the UI Spec and Tech Spec (UI-OPEN-08 to 11, T-21 to T-27).
- `python3 .spec/trace_check.py` prints PASS.
