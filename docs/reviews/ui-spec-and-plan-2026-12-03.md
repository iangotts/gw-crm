# spec-critique: UI Spec v1.0 and plan, 3 Dec 2026

Reviewer: fresh-context read-only reviewer (spec-reviewer instructions, run as a general-purpose agent). Brief: constitution, Business Spec, UI Spec with the screen code, plan with Tech Spec section 8; UI and plan lenses. Report verbatim below.

---

# Report 1: UI Spec (`docs/specs/UI Spec.md` v1.0)

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | major | UI Spec §5 UI-OPEN-01 (line 172) and Appendix A BR-16 (line 214) | BR-16 ("when two roles are added, then both show"). Also the lens rule that claims must match the screen code | The spec says roles "show on imported contacts" and "roles shown". No file in `web/src` shows a role: grepping for `roles`, `booking_manager` and `organizer` finds only tag code (`activity.ts:33`) | Change both rows to "roles are not shown on any screen (T-06)". Change UI-OPEN-01 to cover showing roles as well as editing them |
| 2 | major | UI Spec §3 Follow-ups (line 150) and Appendix A BR-20 (line 218) | BR-20 ("Overdue rows say by how long … marked overdue by 1 day") | The spec claims "Overdue by 3 days". For replies owed and payments, which carry plain dates, the code shows a date instead: `FollowUps.tsx:140` renders `` `Overdue, ${shortDate(i.due)}` ``. Only the datetime to-dos use `dueText` | Either fix the screen to use `dueText` for date-only rows, or record the drift in the decision log and correct the spec text. BR-20 currently fails for replies owed |
| 3 | minor | UI Spec §1 Roles (line 22) and §3 "States on every screen", Blocked row | The spec's own claim that read-only members see the notice on every page (BR-03) | The only notice is at `Pipeline.tsx:109`: "You have read-only access to this band." Contacts, Follow-ups, Templates, Links and the drawers show none | Say the notice appears on the Pipeline only, or log the gap as screen drift to fix |
| 4 | minor | UI Spec §3 Gig drawer (line 102) and §1 Navigation (line 20) | Claim and code do not match: "Escape closes the top one first … also closes … the link builder" | `EmailComposer.tsx`, `CalendarDialog.tsx`, `EmailSettingsDialog.tsx`, `Subscribers.tsx` and `LinkBuilder.tsx` have no Escape handler. With the composer open, Escape closes nothing, because the drawer skips while `.scrim.center` exists. A GigDrawer opened over a ContactDrawer (`Contacts.tsx:193`) closes both at once | Correct the list of sheets that close on Escape, or record these as defects |
| 5 | minor | UI Spec §1 Navigation (line 20) and §4 Phone layout (line 160) | Lens: a CAP must be reachable by a screen. Here CAP-16 ("Each person") is not reachable on a phone, and D-04 makes phone use the main test | `styles.css:781-784` hides the button on phones: "Calendar set-up is done on a computer" | State in the spec that the Calendar dialog (S-18) is desktop-only and log the trade-off, or show the button on phones |
| 6 | minor | UI Spec §1 Roles (line 22) and Appendix A BR-04 (line 236, S-18) | The claim "Admin-only settings show read-only to members" does not match the code | `CalendarDialog.tsx:142` uses `{admin && !needsReconnect && (`, so non-admins do not see the band-calendar settings at all | Change the S-18 text to "hidden from non-admins" (S-14 really is read-only), or show the settings read-only |
| 7 | minor | UI Spec §3 Calendar (line 116) | Constitution 3.1: no behaviour the spec does not state | The dialog offers "Also put it on the calendars of members who share one" (`CalendarDialog.tsx:163`). Neither the UI Spec nor BR-38 mentions it | Add the option to S-18, with a BR-38 note or a decision-log entry, or remove it |
| 8 | minor | UI Spec Appendix A BR-17 (line 215, S-13) | Claim and code do not match: "Red Do not email chip" in the composer | The composer shows an error line instead: "This address bounced or is blocked, so it cannot be emailed." For an unsubscribed contact it shows only a confirm checkbox, and no Do not email marker | Change the S-13 effect to "blocked message; confirm checkbox for unsubscribed" |
| 9 | minor | UI Spec §3 Follow-ups (line 150), "Marked paid" | BR-43 ("marks each payment paid, with the date received") | `FollowUps.tsx` sends `paid_on: today` without asking for a date. The button text is also "Mark paid", not "Marked paid" | Make the row open a date prompt, or state that Follow-ups records today's date. Fix the button label in the spec |
| 10 | minor | S-04 / S-20 error state (no spec line covers archived gigs) | Lens: navigation dead ends | `api.ts:66` says "This gig is archived. Restore it to change payments." No screen offers a restore (grepping `web/src` for "restore" finds nothing) | Reword the message, or add to the spec that archiving cannot be undone on screen |

## Questions for the author
- BR-03 says a read-only member sees "no edit control". GigDrawer, ContactDrawer and the to-do checkboxes show disabled fields (`disabled={!canEdit}`) rather than hiding them. Does a disabled field count as "no edit control"? If not, BR-03 fails on S-04, S-07 and S-08.
- BR-03 says read-only members "cannot change anything". A read-only member can still connect and share their own calendar in S-18. Is that intended under CAP-16 ("each person")? If it is, should BR-03 carve it out?
- BR-12 "lacks … fee": `stages.ts` treats a fee note alone as having a fee, so Missing details does not show. Is that intended?
- BR-34 says undo is not possible "unless the address bounced". `Public.tsx` has no bounced state: a bounced address sees the normal Unsubscribe prompt and the Undo button. What should S-17 show?

## Checked and clean
- `python3 .spec/trace_check.py` prints PASS. Every BR and CAP appears in Appendix A, or is marked as deferred or not built.
- Header pages, hash routing and the Sign out button match S-01 to S-03 (`App.tsx`, `route.ts`). The band picker lists only the person's own bands. The login hint text matches.
- Pipeline: the six columns, "Show N with past dates", latest 8 with Show all, search showing past-dated leads, and the card flags (`stages.ts:flagsFor`) all match BR-11 and BR-12.
- Gig drawer: the postponed checkbox shows only on Confirmed (BR-07), the lost reason only on Lost (BR-09), archive needs a second click (BR-10), Save sends only changed fields, and every BR-13 lead field is present.
- Email composer: the BR-28 blocks, the unsubscribed confirm, Send disabled while busy (BR-29), and the server messages for the daily cap and missing sender (BR-30, BR-31) all match. Email settings are read-only for non-admins.
- The money panel matches BR-41 to BR-43 (plan, gap note, mark paid with date, remove blocked while paid).
- Consent panel, export limited to editors, and public pages (trap field, consent tickbox, thank-you text, unsubscribe confirm and undo, bad-link message) all match.
- Link builder: http and https only, the plain-language line, and recording a click by hand.
- Activity log: the author is shown on each entry (BR-52) and the due date appears only on To do.
- BR-47 holds: the import writes "[Import] … no status" into the gig notes. The BR-15 message text exists in `api.ts`.
- Loading and empty texts exist on every list screen.

---

# Report 2: Plan (`docs/plan.md`)

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | major | Step 9 (Deploy to Railway) | Constitution 8.10: creating a login and creating `FORM_SECRET`, `CALENDAR_KEY`, SendGrid or Google keys are human gates. The plan header also says a gate must name "the exact action" | The step's verification says "login works", but the seed (`db/seeds/001_…sql`) creates only tenants and import rules, so a login has to be created first. Setting "the variables in the README" also creates the secrets. Neither action is named | List `create-user` and secret creation as named gated actions in step 9, each with how to undo it. Note that `FORM_SECRET` must differ between staging and production and must never rotate in production (8.5) |
| 2 | major | Steps 4, 7, 8 | Constitution 3.1 and 3.2: spec changes come before code, with a version bump | No step updates the UI Spec (UI-OPEN-01, CAP-02/03 "Not built"), the Tech Spec (T-04/T-05/T-06) or the decision log (G-04, G-11 answers) before the build. For example, step 8 adds a new "agent role" that no spec defines | Add a spec-update sub-step, or a dependency on one, to each of these steps, naming the IDs and the changelog line |
| 3 | minor | Step 10 "Depends on: 8" | Ordering. An agent cannot log in to a deployed instance, or hold a Paperclip secret for one, before step 9 | The verification says "The agent logs in, picks a band, creates a test contact" | Change the dependency to 8 and 9 |
| 4 | minor | Step 2 | Business Spec intro: "A rule that no source states is not in this spec" | The "22 memberships" figure is not in BR-46, whose plan figures list fans, groups, copied, gigs, undated and venues only. The verification also tests only "a wrong gig count" | Add 22 memberships to BR-46 with a changelog line, or drop it. Extend the test to cover a wrong membership count |
| 5 | minor | Steps 1 and 7 (BR-06) | Constitution 6.2: each step's verification is defined before the step is built | Step 1 claims BR-01 to BR-45, which includes BR-06, but the Tech Spec says BR-06 is "Verified by: None (T-10)". Step 7 can become "Not planned", which would leave BR-06 with no verification anywhere | Add a `create-user` 12-character test to step 1 or to its own step, whatever G-11 decides |
| 6 | minor | "Not planned" table and step 7 | ID coverage of the UI Spec's local IDs | UI-OPEN-02 (the password reset and invite screens wait for G-11) is not named in any step or under "Not planned". UI-OPEN-01 and UI-OPEN-03 are | Add UI-OPEN-02 to step 7's IDs |
| 7 | minor | Step 0 | Plan header: "`spec-build` may start only after Ian approves the three specs and this plan" | Step 0's verification checks only "Specs show `Status: Approved`". The plan's own status is not checked | Add "plan.md shows Status: Approved" to step 0's verification |

## Questions for the author
- Step 6 restores a backup before cutover, when production holds only seed rows. Does "row counts match" on an almost empty database meet the intent of BR-54? Should the drill be repeated after step 13?
- Step 9 says "staging first", but no step names the production deploy that step 13 imports into. Is production a separate gated step, or is it part of step 9?
- Step 12 asks for "a scratch copy of production". Is it a Railway database (a spend gate) or a local one?

## Checked and clean
- BR coverage: all 56 BRs appear in at least one step (BR-46 to BR-50 in steps 2, 3 and 12; BR-52 to BR-56 in steps 6, 8, 10, 13 and 14). No BR needs to sit under "Not planned".
- T coverage: T-01 to T-10 each appear in a step, or under "Not planned" with a reason (T-02, T-08).
- G coverage: G-03, G-04, G-11, G-13 and G-14 are in step 0, G-09 in step 11, the rest under "Not planned", and G-12 is closed.
- Irreversible or gated actions are marked HUMAN GATE: spend (6), deploy and publishing (9), credentials (10), the production import and GW-GIG changes (13), and the go or no-go (14). Migrations are gated in steps 7 and 8.
- The dependency chain to cutover holds: 13 depends on 6, 11 and 12; 12 depends on 2, 3 and 9; 9 depends on 1; 1 depends on 0.
- Every step has a concrete verification (a test, a command or a written record in `docs/reviews/`). Step 5 adds Playwright to `verify.commands`, in line with T-01.
- `.spec/config.json` lists the five verify commands that step 1 refers to.
