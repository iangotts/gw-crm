# spec-critique (second run): UI Spec v1.2 and plan revision c, 3 Dec 2026

Reviewer: fresh-context read-only reviewer (spec-reviewer instructions, run as a general-purpose agent). Brief: constitution, Business Spec, UI Spec with the screen code; plan with Tech Spec gap register and UI-OPEN entries; UI and plan lenses. Report verbatim below.

---

# Report 1: UI Spec

## Verdict: FAIL

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | blocker | UI Spec §3 "Subscribers and consent" (S-15, line 133) and Appendix A BR-36 (line 248) | BR-36 ("The export holds only people with a subscribed record"). Also the lens rule that claims about built screens must match the code | `Subscribers.tsx` offers a "Who" select with `unsubscribed`, `bounced` and `suppressed` options, and the server honours it (`src/routes/subscribers.ts:14,37`, `s.status = $1`). The spec says "Only people with a Subscribed record are included" | Record the breach as a new UI-OPEN item and a Tech Spec T- entry with a plan step that removes the status choice from the screen and the route. Until then, correct the S-15 text so it does not claim compliance |
| 2 | major | Appendix A BR-24 (line 236) and BR-38 (line 250) | Lens: claims about built screens must match the code. Constitution 1.3: conflicts are not resolved silently | `LinkBuilder.tsx:27` `useState(gigTitle ? slug(gigTitle) : '')`, with placeholder "For example smith-wedding" (line 147). No token exists. The BR-38 row says "no event shows the client's name", but T-18 says the event description still holds "Contact: <client name>" | Mark both rows "(planned, A3 / step 15)" and "(planned, A9)", and state today's behaviour as the §3 Links text already does |
| 3 | major | UI Spec §3 "Plain-language rule for links" (line 163) | BR-26 and D-09: every open is recorded against the contact. Lens: rules shown to users must match the BR text | The screen says "It does not name the person, so a visit shows which link worked, not who clicked" (`LinkBuilder.tsx:158`), and the spec keeps that rule unqualified | Rewrite the rule to match D-09 (the address holds a token that GW-CRM links to the contact; no name, email or id). Mark the current wording as superseded once step 15 ships |
| 4 | major | UI Spec §3 Gig drawer (line 101, "people and place") and Appendix A CAP-04 and CAP-20 | Lens: navigation dead ends. BR-12 flags "Missing details" for a booked gig with no contact, and BR-45 gives no testimonial to-do without one | `GigDrawer.tsx:214-227` shows the contact and venue as static text (`'No contact yet'`). No component sends `contact_id` or `venue_id` except `NewGigDialog.tsx:46-47`. After a gig is created, its contact and venue cannot be set or changed, and the drawer has no way to open the contact | Add contact and venue search boxes to the drawer in S-04 (and a link to the contact drawer), or log it as a UI-OPEN item with a default and a plan step |
| 5 | major | UI Spec §3 Contacts and contact drawer (lines 157-158), Appendix A CAP-07 | CAP-07 outcome ("roles, tags, company, local flag and their gigs"). Lens: every CAP is reachable by a screen | No screen shows or sets the local flag. The contact route never writes `is_local` (`src/routes/contacts.ts:7,24`), yet S-15 filters the export by "Local only / Not local" | Add the local flag to the contact drawer's Details, or open a UI-OPEN item (with a T- entry for the API) as UI-OPEN-01 does for roles |
| 6 | major | S-22 (line 145) and S-21 (lines 147-151) | Lens: every blocked and error state. BR-57 ("given a used link, then it is refused"), BR-06, BR-58, G-29 | S-22 defines only the request page's answer. It has no state for an expired or used link, a password under 12 characters, or what happens after a successful reset. S-21 does not say how the self-suspend and last-admin refusals show (hidden, disabled, or a message), or what a suspended person sees on their next request | Add these states to S-22 and S-21 before step 7 is built |
| 7 | minor | UI Spec §3 "States on every screen", Blocked row ("Send is disabled with the reason") | Lens: blocked states. BR-31 | `EmailComposer.tsx` sets `ready` to false when `cfg.can_send` is false. When settings exist but the provider is `none` (`src/routes/email.ts:50`), Send is disabled and no reason is shown | Show "Email sending is not turned on for this server yet" in the composer, and list that case in the spec |
| 8 | minor | S-17 (lines 138-140) | BR-34 (the link never changes a bounced or suppressed status). Lens: blocked states | `Public.tsx` handles only `unsubscribed` and shows everyone else the "Unsubscribe from …?" prompt. After plan step A1, a bounced person who presses Unsubscribe gets the same prompt back, with no explanation | Define what S-17 shows for bounced and suppressed people |
| 9 | minor | S-20 (line 110) | BR-42 has five states, including No fee | The spec lists "Unpaid, Part paid, Paid or Overpaid". The code has `none: 'No fee'` (`money.ts`) | Add No fee to the S-20 status list |
| 10 | minor | S-20 and S-09 error copy (not in the spec) | BR-43 ("the date received … can be any date") | `api.ts:66`: `paid_in_future: 'The date received cannot be in the future.'` The message is wrong even for today's 2-day server limit, and plan step A10 does not change it | Add the message to the S-20 error states, and have A10 remove or reword it |
| 11 | minor | §3 Follow-ups (line 160) and §3 Contact drawer (line 158) | Lens: claims match the code | Played-and-owed rows show "Open gig" (`FollowUps.tsx:121`), not Replied, Done or Mark paid. The contact drawer has an Email consent section between Activity and Links (`ContactDrawer.tsx:203`) | Correct both lines |
| 12 | minor | UI Spec (no section). Contact archive in `ContactDrawer.tsx:263-271` | Constitution 3.1 (no behaviour the spec does not state). Lens: dead ends | The drawer offers "Archive this contact?". No spec line covers archiving a contact, and nothing restores one | Add contact archive (second click, and no restore) to S-07. Raise a Business Spec gap if it is to stay |
| 13 | minor | S-21 and Roles (§1, line 24) | BR-59 / D-11 blocked state for the agent role | `types.ts:2` `Role = 'admin' \| 'member' \| 'read_only'`, and every screen uses `canEdit = role !== 'read_only'`. An `agent` login in the browser would see enabled Send, export and money controls that the server refuses | State that the agent role sees send, export and money controls hidden (as for read-only), or that agents are refused the web app |

## Questions for the author
- S-21 is reached "from the header". On a phone the header is one row (name, band switcher, Sign out) and the Calendar button is hidden. Is the Users page meant to be computer-only, like calendar set-up (G-22)? If so, say so.
- `Login.tsx` BandPicker shows each band's role ("Admin", "Member", "Read-only"). Does the v1.1 changelog line "roles are not shown anywhere" mean contact roles only?
- S-18 says members get the event "as an invitation", but the dialog says "No invitation email is sent". Which wording is meant?

## Checked and clean
- `python3 .spec/trace_check.py` prints PASS. Appendix A covers all 59 BRs and 23 CAPs, with deferred reasons where needed.
- Header pages, hash routing, band switcher, Calendar button and Sign out (`App.tsx`, `route.ts`). The read-only notice appears on the Pipeline only, with the exact text.
- Pipeline: six columns with counts, "Show N with past dates", latest 8 with Show all, search including past dates, the venue left out when it equals the title, the 24-character fee note, the move reverting on refusal, and the card flags (`stages.ts:flagsFor`).
- Gig drawer: section order, jump row, Save sends only changed fields, archive needs a second click, postponed only on Confirmed, lost reason only on Lost, all BR-13 lead fields present.
- Escape behaviour and its gaps match UI-OPEN-05. The Follow-ups wording and the Mark paid date match UI-OPEN-04 and UI-OPEN-06. The archived-gig message matches UI-OPEN-07.
- Email composer: BR-28 blocks, unsubscribed confirm, Send disabled while sending, and the daily cap and sender messages. Email settings are read-only for non-admins, and band-calendar settings are hidden from them. Read-only members can share their own calendar.
- Money panel plan, gap note, mark paid with a date, and remove blocked while paid. The consent panel requires a note for Subscribed.
- Public subscribe page: trap field, consent tickbox, thank-you text, bad-link message. The empty and loading texts quoted in the spec exist. The BR-15 message exists. The author is shown on log entries.

# Report 2: Plan

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | major | Steps A1, A2, 7, 8, 15 ("production is HUMAN GATE") and step 9 | Constitution 8.10 (applying a migration to production; deploying to Railway) and the plan header ("the exact action") | Tech Spec §1: "On every start the container runs `dist/cli/migrate.js`". Any later deploy applies these migrations, but no step names that production deploy. Step 9's actions (a)-(e) do not list the service deploy itself | Add a named gated action to step 9, and a repeatable "deploy commit X to production (applies migrations NNNN)" gate, with how to undo it, referenced by each migration step |
| 2 | major | Step 13 (Depends on: 6, 9, 11, 12) | BR-49 ("Import logins … have no password"), constitution 8.10 (creating a login, changing credentials) | After the production import, the 15 imported logins cannot sign in. Step 7 (self-service reset) is not a dependency, and no step names who sets their passwords or how | Make step 13 depend on step 7, or add a named gated action for setting the imported logins' passwords |
| 3 | major | Step 9 (Depends on: 1, A1 to A4) and step 13 | BR-38 (client name in no calendar event), BR-43. Ordering | Step 9(c) sets the Google keys in production, but A9 (T-18, "Contact: <client name>" in the event) and A10 are not dependencies of step 9 or 13. Real client names would reach Google calendars | Add A9 (and A5 to A10) to step 9's or step 13's dependencies, or record the decision to go live without them |
| 4 | major | Step 7 (and step 8) | Constitution 3.1 (spec changes come before code). Changelog (b) says "spec-first sub-steps in 4, 7, 8" | Rows 7 and 8 have no "Spec first" text. The Tech Spec API table and data model contain no Users or reset routes, no suspended status and no reset tokens (CAP-03: "Not built (T-05)") | Add a "Spec first" sub-step to steps 7 and 8 naming the Tech Spec sections (API table, data model, agent refusals) and the version bump |
| 5 | major | Step 16, Verification column | Constitution 6.2 (verification defined before the step is built) | "Defined when the list arrives" | Write the verification as part of step 16's spec-first update, and mark the step as not startable until then, or move it to "Not planned" until Ian's list arrives |
| 6 | major | Step 1 (BR-36, BR-07…) and "Not planned" | Lens: every BR covered by a step that can satisfy it | Report 1 found `Subscribers.tsx` and `src/routes/subscribers.ts` export unsubscribed, bounced and suppressed lists, against BR-36. Step 1 only verifies, and no step fixes it. The same applies to the CAP-07 local flag and to a gig's contact or venue, which cannot be changed after creation | Add fix steps, starting with BR-36 before cutover (step 13 dependency), or list them under "Not planned" with a reason |
| 7 | minor | Step 13 goal | Constitution 8.10 and the plan header ("exact action and how to undo it") | "import into production" and "change the website subscribe link" name neither the command (`npm run import -- --yes` against which database) nor the undo. The import also creates 15 logins | Name each gated action with its command, target and undo, as step 9 does |
| 8 | minor | Steps A6 and A9 | Constitution 3.1 and 4.4 | A6 lets Ian choose "restore" (new behaviour that BR-10 does not state), and A9 changes the event title "once G-30 is answered". Neither has a spec-first sub-step, and step 0 does not list UI-OPEN-07 among the decisions Ian makes | Add "Spec first" to A6 (if restore is chosen) and to A9's title change. Add UI-OPEN-07 to step 0 |
| 9 | minor | Steps table and "Not planned" | Lens: every G- ID covered or listed with a reason | Closed G-04, G-11, G-12, G-14, G-16, G-17, G-19 to G-25 appear in no step and not under "Not planned" | Add a "Closed gaps: no further work, or covered via BR/T in step N" row |

## Questions for the author
- Step 6 says "Repeat the restore after step 13 with real data", but step 6 is a dependency of step 13, and step 14 does not depend on the repeat. Should the repeat restore be its own step before the go or no-go?
- Steps 4, 7, 8 and 15 have no dependency on step 5 (browser tests), and their verification includes manual checks. Is step 5 meant to come first?

## Checked and clean
- Every BR-01 to BR-59 appears in at least one step (BR-52 in step 10, BR-53 in step 8, BR-54 to BR-56 in steps 6, 13 and 14, BR-57 and BR-58 in step 7).
- Open T-01, T-03 to T-14, T-16 and T-18 to T-20 each map to a step. T-08, T-15 and T-17 are under "Not planned" with reasons. T-02 is closed as ADR-08.
- UI-OPEN-01 is in step 4, UI-OPEN-02 in step 7, UI-OPEN-04 and UI-OPEN-06 in A5, UI-OPEN-05 and UI-OPEN-07 in A6, and UI-OPEN-03 under "Not planned".
- Open G-01, G-02, G-05 to G-08, G-10 and G-15 are under "Not planned". G-03, G-09, G-13, G-18 and G-26 to G-30 are in steps.
- Spec approval (step 0), spend (step 6), keys and secrets including the `FORM_SECRET` no-rotate rule (step 9), the agent login (step 10), GW-GIG checks (step 11), cutover (step 13) and the go or no-go (step 14) are marked HUMAN GATE.
- Every step except 16 has a concrete verification. Step 10 depends on 8 and 9. Step 12 depends on 2 and 3. Step 15 depends on A3. `python3 .spec/trace_check.py` prints PASS.
