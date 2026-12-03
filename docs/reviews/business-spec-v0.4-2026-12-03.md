# spec-critique (third run): Business Spec v0.4, 3 Dec 2026

Reviewer: fresh-context read-only reviewer (spec-reviewer instructions, run as a general-purpose agent). Brief: constitution, spec, decision log, code, previous review; lens for Business Spec plus resolution of the previous findings. Report verbatim below.

---

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | major | BR-20 vs BR-44 (and BR-45) | Contradiction between rules, new in v0.4. BR-20 now drops closed gigs from all three Follow-ups lists, payments included. BR-44 lists "Played gigs that still owe money", and Played is closed. The code keeps Played gigs in payments and owed (`src/routes/activity.ts`, `g.stage <> 'lost'` and `g.stage = 'played'`). Read literally, BR-20 would also hide BR-45's testimonial to-do, which always sits on a Played gig. The code lists every unfinished task. | BR-20: "Finished to-dos, closed gigs and archived gigs are left out" | Limit the exclusion to the lists it was meant for: "closed and archived gigs are left out of replies owed and to follow up; to-dos are listed until finished whatever the gig's stage; payments follow BR-44." |
| 2 | major | BR-62 / BR-33 / BR-15 / G-32 | Rule that cannot be implemented as written, and a gap with no default. "Its consent status still counts" has no defined scope. BR-33 covers only the public form. BR-15 lets a new active contact take an archived contact's email. Nothing then stops a person setting that new contact to subscribed by hand (BR-35), exporting it (BR-36), or emailing an address that bounced or was suppressed (BR-28 checks the contact's own status). | BR-62: "Its consent status still counts (BR-33)" | Say where an archived contact's unsubscribed, bounced or suppressed status counts: the form, consent set by hand, export and send. Or default G-32 to "an archived contact's email blocks a new contact with the same email". Add a testable case for the hand-entered contact. |
| 3 | minor | BR-41 (vs BR-40) | Rule not implementable as written, and a stale marker. "Needs a fee" allows a fee of 0, which BR-40 permits, but planning would then create 0.00 payments that BR-40 forbids. A very small fee (0.01 at 1%) rounds the deposit to 0.00. The code refuses a fee of 0 or less (`payments.ts`: `Number(gig.fee_quoted) <= 0`) but does not handle a deposit that rounds to zero. DL-021 confirmed the deposit rules as built, yet the "[as built, confirm]" mark is still there. | BR-41: "needs a fee and no existing payments" | Write "needs a fee greater than zero". State what happens when the deposit or balance rounds to 0.00 (default: refused). Change the mark to "confirmed: DL-021". |
| 4 | minor | Section 4 header; BR-05, BR-30, BR-32, BR-40 | Untraceable status. G-16 is closed (DL-020 confirmed its values), and BR-60 now says "confirmed: G-16", but BR-05, BR-30 and BR-40 still say "[as built, confirm]". BR-32's rate limits, new in v0.4, are marked "confirm" but no gap asks Ian about them, and G-16 does not list them. The header promises a gap entry for every marked item. | Header: "Values marked [as built, confirm] ... G-16 asks Ian to confirm them" | Change the confirmed items to "confirmed: G-16". Either add the BR-32 limits (5 sign-ups and 60 other requests a minute) to an open gap or log them as confirmed. |
| 5 | minor | CAP-21 vs BR-58 | Missing or contradictory actor. DL-021 says only the Operator creates agent logins. CAP-21 still says "approved by admin", and no rule says what an admin does to approve an agent. Nor does any rule say whether an admin can suspend an agent login or change its role from the Users page (BR-58 lists only the admin, member and read-only roles). | CAP-21: "Agent, approved by admin" | Make the actor "Operator creates the login on the admin's written request". Say in BR-58 whether an admin may suspend or restore an agent login. |
| 6 | minor | BR-38 (title) | Gap with no default, new in v0.4. The title is "the band, the event type and the venue", but event type and venue are both optional (`0004_gigs.sql`: `event_type text`, `venue_id uuid` nullable). The rule does not say what the title is when either is empty. | BR-38: "The event title is the band, the event type and the venue" | Add a fallback, for example "parts that are empty are left out; with neither, the title is the band and 'Gig'". |
| 7 | minor | BR-20 | Undefined or conflicting term. "Open" is defined in section 4 as a gig stage term, but BR-20 applies it to to-dos. Section 4 defines "finished" for to-dos. | BR-20: "to follow up (open to-dos and gigs with a next action date)" | Change it to "unfinished to-dos". |
| 8 | minor | BR-02 vs BR-58 / CAP-02 | Undefined action. BR-02 and BR-58 talk about "removal" and "remove ... the band's last admin". But CAP-02 and BR-58 give the admin only add, change role, suspend, restore and send a reset. No rule says whether removal is a separate action from suspension. | BR-58: "cannot suspend themselves or remove or demote the band's last admin" | Either define removal (who does it, and what happens to that person's records) or replace "removal" and "remove" with "suspension" and "suspend" in BR-02 and BR-58. |

## Questions for the author
- BR-38 and BR-61: the venue goes in the event title, and for private events the venue is often the client's home ("Smith residence"). Should a venue name count as possibly naming the client, as the gig title now does?
- BR-61: does "members who share one" include read-only members who share their calendar (BR-03)? The code adds every sharing user, whatever their role.
- BR-59: does "update contacts" let the agent change consent by hand (CAP-14, BR-35), archive contacts or gigs (BR-10, BR-62), or edit templates (CAP-10)? None of these is money or a send, so BR-59 as written allows them.
- BR-57 and BR-58: can an admin send a password reset to a person who is suspended in that band but active in another?
- BR-45: a gig first marked Played with no contact gets no to-do. If a contact is added and the gig is marked Played again, does it get one? The code would create it then, which "once per gig" does not settle.

## Checked and clean
- `python3 .spec/trace_check.py` passes (BR 62, CAP 23, D 13, G 32). Appendix B covers CAP-01 to CAP-23.
- The v0.4 change log names the IDs touched and matches DL-021's list. The one difference is BR-36, which DL-021 lists only for the code fix A11; BR-36's text is unchanged.
- Each DL-021 default appears in the spec:
  - agent and budget: BR-59
  - a link needs a contact: BR-25
  - event title: BR-38, with G-30 closed
  - only the Operator creates agent logins: BR-58
  - a suspended login's reset is answered as for an unknown email: BR-57
  - what an open stores: BR-26
  - erasure by the Operator: G-31
  - no restore of archived contacts on screen: BR-62
  - suspension per band: section 4 terms and BR-58
- Against the code:
  - BR-41's example: Postgres `round(numeric, 2)` rounds half away from zero, so 1,001.01 at 33% gives 330.33 and 670.68.
  - BR-32's 5 and 60: `src/app.ts` publicLimit.
  - BR-05's 10: `loginLimit`.
  - BR-60's sliding 14 days: `src/sessions.ts`, which extends the expiry at most once an hour.
  - BR-61's no invitation email: Google calls use `sendUpdates=none`.
  - BR-11's limit of 8: `COLLAPSED_COUNT = 8` in `Pipeline.tsx`.
  - BR-45's two days after the stage change: `src/routes/gigs.ts`.
  - The Operator's "turned off" login: `user.is_active`.
- Where the code still lags the spec (contact name in calendar events, links without a contact, proxy trust), the gap is recorded as plan steps A3, A9 and A13 and T-21 to T-27 under DL-021. These are not spec defects.
- Every open gap has an owner and a default: G-01 to G-03, G-05 to G-10, G-13, G-15, G-26 to G-29, G-31, G-32.
- BR-21, BR-27, BR-53 and BR-59 agree that only a person sends. BR-03 and BR-36 agree on export rights, and BR-59 adds the agent refusal.

## Previous findings
1. Resolved. BR-59 now refuses setting a budget, and its test covers it (DL-021).
2. Resolved. BR-25 refuses a link for a gig with no contact (DL-021). The code fix is planned under DL-021.
3. Resolved. BR-38 sets the title to band, event type and venue, its test covers the title, and G-30 is closed (DL-021). New gap: finding 6.
4. Resolved as worded. BR-20 now says "finished to-dos, closed gigs and archived gigs". The new wording contradicts BR-44: finding 1.
5. Resolved. BR-11 orders by "the latest gig dates, newest first", with a test using 9 Played gigs.
6. Resolved. BR-45 says "due two days after it is marked Played".
7. Resolved. CAP-19 and CAP-23 name the Operator, and the admin keeps the check, go or no-go and sign-off.
8. Resolved. Section 4 defines "suspended login". BR-05 uses the term, and BR-57 answers a suspended login as for an unknown email (DL-021).
9. Resolved. New BR-60 covers the 14-day sliding session, mapped to CAP-01.
10. Resolved. BR-32 states 5 sign-ups and 60 other requests a minute per IP address. These values have no gap entry: finding 4.
11. Resolved. BR-41 rounds half away from zero to the cent, with a deposit-value test (330.33).
12. Resolved. CAP-16's actor now includes the admin option, and new BR-61 has a testable statement.
- Q1 (admin creating an agent login): resolved in BR-58, only the Operator. Admin approval in CAP-21 is still undefined: finding 5.
- Q2 (G-29 in BR-58): resolved. BR-58 states it and its test covers it.
- Q3 (Confirmed gig with a reply-by date): not resolved. The critique summary says "the built behaviour stands", but there is no DL entry and no spec text.
- Q4 (what rollback does): resolved. G-03's default is now "re-enters new leads and gigs in GW-GIG by hand".
