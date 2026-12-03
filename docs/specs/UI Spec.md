# GW-CRM — UI Spec v1.2

Implements: Business Spec v0.3   ·   Status: Draft   ·   Owner: Ian

Light pages, a deep indigo header, deep indigo buttons, gold as the main accent and purple for secondary controls. The look follows the ZenAlpha Regal Logic style guide, adjusted for dark buttons.

## Change log
| Version | Date | Change | IDs touched |
|---|---|---|---|
| 0.x | 10 Nov 2026 | Design document `docs/designs/ui-spec.md`, brought in line with the code after the 10 Nov drift report | None (no IDs then) |
| 1.0 | 3 Dec 2026 | Moved to `docs/specs/`. Added the screen inventory, states, open questions and traceability to the Business Spec. No behaviour changed | All CAP and BR shown on screens |
| 1.1 | 3 Dec 2026 | Fixes from spec-critique (`docs/reviews/ui-spec-and-plan-2026-12-03.md`): read-only notice is on the Pipeline only; band-calendar settings hidden from non-admins; calendar set-up is computer only; members' calendar option recorded (G-19); Escape list matches the screens; roles are not shown anywhere; composer shows a blocked message, not a chip; Follow-ups wording and known screen defects listed as UI-OPEN-04 to UI-OPEN-07 | BR-03, BR-04, BR-16, BR-17, BR-20, BR-43, G-19, G-21, G-22 |
| 1.2 | 3 Dec 2026 | Follows Business Spec v0.3: Users page (S-21) and password reset pages (S-22) planned; tracking links per contact with opens in the activity log; read-only may share own calendar; no client name in calendar events | CAP-02, CAP-03, CAP-11, BR-03, BR-24, BR-26, BR-38, BR-57, BR-58, BR-59 |

## 1. Principles and navigation

- **One job per screen.** The pipeline answers: what needs my attention next?
- **Phone first for actions.** Leads arrive on a phone, so the main actions work with a thumb.
- **Plain words.** Buttons say what they do (Add gig, Save changes). Errors say what went wrong and what to do.
- **Read-only is visible.** People who can't edit see no edit controls and a short notice.

Navigation: the header has five pages (Pipeline, Contacts, Follow-ups, Templates, Links), a band switcher, the Calendar button and Sign out. The page is chosen by the address, for example `#/contacts`. Drawers and dialogs open over a page; Escape closes the top one first. On a phone the pages become a tab bar at the bottom (see Phone layout).

Roles: read-only members see every page. Edit fields in drawers are shown disabled, and other edit buttons are hidden. The notice "You have read-only access to this band." appears on the Pipeline only (BR-03). Email settings show read-only to members; band-calendar settings are hidden from them (BR-04). A read-only member can still connect and share their own calendar (G-21).

## 2. Screen inventory
| Screen | Name | Role | CAP |
|---|---|---|---|
| S-01 | Login | Anyone | CAP-01 |
| S-02 | Band picker and switcher | Member of two bands | CAP-01 |
| S-03 | Gig pipeline | All roles | CAP-05 |
| S-04 | Gig drawer | All roles (edit: admin, member) | CAP-04, CAP-05, CAP-06 |
| S-05 | New gig | Admin, member | CAP-04, CAP-20 |
| S-06 | Contacts | All roles | CAP-07 |
| S-07 | Contact drawer | All roles (edit: admin, member) | CAP-07 |
| S-08 | Activity log (in S-04 and S-07) | All roles (log: admin, member) | CAP-08 |
| S-09 | Follow-ups | All roles | CAP-09, CAP-17, CAP-18 |
| S-10 | Templates | All roles (edit: admin, member) | CAP-10 |
| S-11 | Links | All roles (edit: admin, member) | CAP-11 |
| S-12 | Link builder (in S-04 and S-07) | Admin, member | CAP-11 |
| S-13 | Email composer | Admin, member | CAP-12 |
| S-14 | Email settings | Admin (others read-only) | CAP-12 |
| S-15 | Subscribers and export | All roles (export: admin, member) | CAP-15 |
| S-16 | Consent panel (in S-07) | Admin, member | CAP-14 |
| S-17 | Public subscribe and unsubscribe pages | Fan, no login | CAP-13 |
| S-18 | Calendar dialog | Each person; admin settings | CAP-16 |
| S-19 | Calendar panel (in S-04) | All roles | CAP-16 |
| S-20 | Money panel (in S-04) | All roles (edit: admin, member) | CAP-17 |
| S-21 | Users (planned) | Admin | CAP-02 |
| S-22 | Forgotten password and set new password (planned) | Anyone | CAP-03 |

## 3. Screens

### States on every screen

| State | What shows |
|---|---|
| Loading | "Loading" in place of the list or panel |
| Empty | A plain sentence that says what to do next, for example "No new leads. Add one with New gig.", "No contacts yet. Add one with New contact.", "No replies owed. Nobody is waiting on you." |
| Error | The server's message in words, and what to do. A move that the server refuses reverts and says why. "Could not load the list. Try again." in search boxes |
| Blocked | Read-only: edit fields disabled or hidden; read-only notice on the Pipeline. Email: Send is disabled with the reason (BR-28). Admin settings: email settings read-only, band-calendar settings hidden |

### Visual language

The tokens live in `web/src/styles.css`.

| Token | Value | Use |
| --- | --- | --- |
| Page (`--cream`) | #FDFBF7 | Background |
| Surface | #FFFFFF with a gold border | Cards, sheets |
| Dim | #F7F3E9 | Side areas, tags |
| Ink | #1A1030 | Text: a near-black indigo |
| Ink 2 | #5B5470 | Secondary text: a muted purple-grey |
| Dark (`--charcoal`) | #180830 | Header, primary buttons, date stubs: the brand deep indigo |
| Gold | #E2C36A | Header rule, borders, active tab |
| Gold deep | #C9A13C | Brand gold, used sparingly |
| Gold pale, gold soft | #F5E9C5, #EFE6CB | Quiet fills and dividers |
| Purple | #7B2FE0 (deep #5019B0) | Outlined secondary buttons, links, focus |
| Alert | #8F2A2A on #FBEAEA | Errors, Do not email, overdue |

Stage colours: New #5F7A99, Evaluating #7A5BA6, In conversation #C9A227, Confirmed #4E8B63, Played #8A8C86, Lost #B05A5A.

Type: Newsreader semi-bold for headlines, Inter medium for interface text. Both are self-hosted (`@fontsource-variable`).

The style guide's colour table was empty. The palette was later moved to the brand indigo and purple, and the stage colours are kept as first chosen. The guide makes primary buttons gold with dark text. Ian asked for dark, so primary buttons are deep indigo.

### Pipeline (S-03)

- Dark header with the GW-CRM name, a band switcher and Sign out, over a 3px gold rule.
- Six columns by stage, each with a count. A gig card is a ticket: dark date stub on the left, title, venue (left out when it is the same as the title), contact, fee and source tags. Confirmed and Played cards show a payment chip.
- The fee chip shows the quoted amount alone. With no quote it shows the fee note, cut to 24 characters, or the lead's budget. The full note is in the drawer and on hover.
- Drag a card to another column, or use the select on the card. The move shows at once and reverts with a message if the server refuses.
- Order answers "what needs me next". New, Evaluating and In conversation show upcoming dates first, soonest at the top, then undated leads. Leads whose date has passed are folded behind a "Show N with past dates" button. Confirmed shows past gigs first, so they get marked played, then upcoming ones.
- Played and Lost show the latest 8, newest first, with a Show all button.
- Search shows past-dated leads too.
- Search covers gig, venue and contact names.
- Flags on cards: Postponed; Played? on a booked gig whose date has passed; Past date on an open lead; Missing details on an upcoming booked gig with no date, start time, contact or fee; Reply by or Reply overdue; Follow up due.

### Gig drawer and New gig (S-04, S-05)

- The drawer holds, in order: details (stage, date, times), people and place, follow-up, lead details, notes, money (including the fee quoted and fee note), calendar, activity and links.
- A row of buttons in the drawer's header jumps to Details, Follow-up, Money, Activity and Links. The header stays in view while scrolling, so the row is always there.
- Save sends only the fields that changed.
- Archive needs a second click to confirm.
- New gig asks for a name first. Contact and venue are search boxes that can add a new record inline.
- Escape closes the gig drawer, the contact drawer, New gig, search boxes, the link editor on the Links page and the template editor. A drawer does not close while a centred dialog is open over it. The email composer, Calendar dialog, Email settings, Subscribers and the link builder inside a drawer do not close on Escape, and a gig drawer opened from a contact drawer closes both (UI-OPEN-05).

### Money in the gig drawer (S-20)

- Starts with the fee quoted and fee note, then shows what was received, what is still to come, and a status: Unpaid, Part paid, Paid or Overpaid.
- Money shows whole dollars without cents ("$2,500") and cents only when there are some, everywhere in the app.
- Plan deposit and balance takes a deposit percent. It rounds the deposit once and makes the balance the remainder, so the two always add up to the fee.
- Other payment adds a single payment with a type, an amount and a due date.
- A person marks each payment paid with the date received. Nothing is guessed from a bank.
- A note shows when planned payments don't match the fee. A received payment can't be removed until it is marked not paid.

### Calendar (S-18, S-19)

- The Calendar button in the header opens a dialog. It is hidden on phones: calendar set-up is done on a computer (G-22). Each person connects their Google Calendar and chooses which calendar each band may check for conflicts, or Not shared.
- An admin also chooses where confirmed gigs are added, the time zone for gig times, and whether to also put each event on the calendars of members who share one, as an invitation (G-19). Non-admins do not see these settings.
- In the gig drawer, the Calendar panel shows who is busy on the gig's date. It shows only busy times, never event names. With no date it says to add one.
- A sync problem shows on the gig with a Try again button. If Google isn't set up on the server, the dialog says the calendar link is not turned on.

### Email (S-13, S-14)

- Contacts and gigs have a Send email button. The composer has a subject and message, and can start from a template. The signature is added when it is sent.
- Send is blocked while a placeholder is unfilled, when the contact has no email address, or when the address bounced or is blocked. An unsubscribed contact needs an explicit confirm.
- Email settings (from Templates) set the from name, from address, reply-to inbox and signature. Only an admin can change them; others see them read-only.

### Subscribers and consent (S-15, S-16)

- Contacts has an Email list button. It shows counts by consent (Subscribed, Unsubscribed, Bounced or blocked, No consent recorded) and the band's sign-up page address.
- Export for bulk email filters by tag and by where people live (Anywhere, Local only, Not local) and downloads a CSV. Only people with a Subscribed record are included. Only members who can edit can export.
- The contact drawer has a consent panel: Subscribed, Unsubscribed, Bounced, or Suppressed, never email.

### Public pages, no login (S-17)

- `/subscribe/<band slug>`: email, optional first name and a consent tickbox. A hidden trap field and a minimum fill time stop bots. It ends with "Thanks, you are on the list".
- `/unsubscribe/<token>`: confirms the unsubscribe and offers to undo it.
- A bad link or an unknown band shows a plain message.

### Login (S-01, S-02)

- Email and password. A person in more than one band picks one after signing in. The band switcher in the header changes it later, and shows a short name ("Jane Blonde").
- Under the button today: "Forgotten your password? Ask your band's admin to set a new one". Planned (S-22): a "Forgotten your password?" link to a page that asks for an email and always answers "If that email has a login, we have sent a link" (BR-57); the link opens a page to set a new password of at least 12 characters.

### Users (S-21, planned)

- Admins only, from the header. One row per login in the band: name, email, role (admin, member, read-only, agent), status (active or suspended), last sign-in.
- Actions: Add user (name, email, role), Edit (name, role), Suspend or Restore (with a confirm), Send password reset. An admin cannot suspend themselves or demote the band's last admin (G-29).
- Empty state: never empty (the admin is listed). Errors in words, for example "That email already has a login in this band."

### Contacts, follow-ups, templates and links (S-06 to S-12)

The header has five pages: Pipeline, Contacts, Follow-ups, Templates, Links. On a phone they become a tab bar at the bottom, and the New buttons float above it.

- **Contacts:** one row per person with email, phone, tags, open gigs and when they were last contacted. Tag chips filter the list. Tags show as words ("Event organizer"), though they are stored as typed. A person whose email is unsubscribed, bounced or suppressed shows a red Do not email chip.
- **Contact drawer:** quick call and email links, their gigs, then Activity, Links and Details, in that order, because the log is what people come back to.
- **Activity log:** choose Call, Voicemail, Text, Email, Note or To do, write what happened, and log it. Email and text can start from a template. A to-do has a due date and a checkbox.
- **Follow-ups:** three lists. Replies owed. To follow up (to-dos and gigs to chase). Payments (unpaid payments with a due date, and played gigs that still owe money). Overdue rows have a red edge. To-dos say "Overdue by 3 days", or "Overdue since Oct 2024" after a month; replies owed and payments currently show "Overdue, <date>" instead (UI-OPEN-04). Each row has one button: Replied, Done or Mark paid. Mark paid here records today as the date received (UI-OPEN-06); the Money panel asks for the date.
- **Templates:** cards with Copy and Edit. Placeholders {first\_name}, {name}, {band} and {gig} fill in when used.
- **Links:** the band's shareable pages, each with how often it was sent and clicked. In a contact or gig, the link builder makes a link unique to that contact (planned, D-09); every open then shows in the contact's activity log as "Opened <link name>". Today it shows the tagged address as you type, then creates and copies it.
- **Plain-language rule for links:** the screen says the address names the band, how it was sent and the campaign, not the person.

## 4. Components and copy

### Phone layout

- Applies below 761px wide. No sideways scrolling at 390px wide.
- Header is one row: name, band switcher, Sign out.
- Stage tabs replace the columns, with a count on each.
- Floating New gig button at bottom right.

### Accessibility

- Visible keyboard focus, labelled fields, drawer and dialog roles, and a status message for every save or move.
- Colour is never the only signal: stages also have names and counts.

## 5. Open UI questions
| ID | Question | Default | Status |
|---|---|---|---|
| UI-OPEN-01 | Contact roles (booking manager, organizer, and so on) are stored for imported contacts but are not shown on any screen and cannot be added or changed (Tech Spec T-06). Where should they be shown and edited? | Details section of the contact drawer | Open |
| UI-OPEN-02 | Password reset and Users screens (CAP-02, CAP-03) | Answered 3 Dec 2026: S-21 and S-22 above, built in plan step 7 | Closed |
| UI-OPEN-03 | The stage colours were first chosen as guesses and shipped unchanged. Confirm them | Keep as shipped | Open |
| UI-OPEN-04 | Replies owed and payments show "Overdue, <date>" rather than how long overdue, against BR-20 | Fix: use the same wording as to-dos (plan step A5) | Open |
| UI-OPEN-05 | Escape does not close the email composer, Calendar dialog, Email settings, Subscribers or the drawer's link builder, and closes two drawers at once when a gig drawer is opened from a contact | Fix: one top-sheet-first Escape rule (plan step A6) | Open |
| UI-OPEN-06 | Mark paid on Follow-ups records today without asking for the date received (BR-43) | Fix: ask for the date, today pre-filled (plan step A5) | Open |
| UI-OPEN-07 | The archived-gig money message says "Restore it to change payments", but no screen restores an archived gig | Fix: add a way to restore an archived gig, or reword the message; Ian chooses (plan step A6) | Open |

## Appendix A — Traceability
| CAP / BR | Screens | UI effect |
|---|---|---|
| CAP-01 | S-01, S-02 | Email and password; band picker after sign-in; switcher in the header |
| CAP-02 | S-21 (planned) | Users page; today the `create-user` command |
| CAP-03 | S-01, S-22 (planned) | Forgotten password link and reset pages |
| CAP-04 | S-05, S-04 | New gig asks for a name first, then lead details in the drawer |
| CAP-05 | S-03, S-04 | Columns by stage, drag or select to move, flags, archive |
| CAP-06 | S-04 | Lead details: decision, decline reason, credits, band pitched |
| CAP-07 | S-06, S-07 | List, tag chips, search, drawer |
| CAP-08 | S-08 | Kind picker, text, log; to-do with due date and checkbox |
| CAP-09 | S-09 | Three lists, one button per row |
| CAP-10 | S-10 | Cards with Copy and Edit |
| CAP-11 | S-11, S-12, S-08 | Shareable pages with counts; builder makes a per-contact link; opens appear in the activity log (planned) |
| CAP-12 | S-13, S-14 | Composer with template start; settings for sender |
| CAP-13 | S-17 | Public sign-up and unsubscribe pages |
| CAP-14 | S-16 | Consent states with where they agreed |
| CAP-15 | S-15 | Counts by consent; filtered CSV download |
| CAP-16 | S-18, S-19 | Connect, share per band, admin destination; busy times on the gig |
| CAP-17 | S-20, S-09 | Fee, plan, payments, status; Payments list |
| CAP-18 | S-09, S-08 | Testimonial to-do appears in the log and To follow up |
| CAP-19 | None | Command line only |
| CAP-20 | S-05 | Venue search box that can add a venue inline; no venues page |
| CAP-21 | None | Agents use the API |
| CAP-22 | None | Not built |
| CAP-23 | None | Operations only |
| BR-03 | All | No enabled edit controls, read-only notice on the Pipeline; read-only members can still share their own calendar in S-18 |
| BR-04 | S-14, S-18 | Email settings read-only for non-admins; band-calendar settings hidden from them |
| BR-05 | S-01 | One message for every failed login |
| BR-07 | S-03, S-04 | Postponed checkbox only on Confirmed |
| BR-08 | S-08 | Stage moves appear in the gig's log |
| BR-09 | S-04 | Lost reason field shown on Lost |
| BR-10 | S-04 | Archive needs a second click |
| BR-11 | S-03 | Order and "Show N with past dates" |
| BR-12 | S-03 | Card flags |
| BR-13 | S-04, S-05 | Lead details section |
| BR-14 | S-04 | Band pitched field |
| BR-15 | S-06, S-07 | "A contact with that email already exists in this band." |
| BR-16 | S-06, S-07 | Tags as words; roles not shown yet (UI-OPEN-01) |
| BR-17 | S-06, S-13 | Red Do not email chip on Contacts; the composer shows "This address bounced or is blocked" and a confirm checkbox for unsubscribed |
| BR-18 | S-08 | Due date only on To do |
| BR-19 | S-07 | Gig notes appear on the contact log |
| BR-20 | S-09 | Overdue red edge and wording (date-only rows: UI-OPEN-04) |
| BR-21 | S-09, S-13 | Rows are reminders; only Send sends |
| BR-22 | S-10, S-13 | Placeholders listed; unfilled ones block Send |
| BR-23 | S-12 | Builder refuses non-web addresses |
| BR-24 | S-11, S-12 | The address shows a token, never the person's name; the campaign is never pre-filled from the gig |
| BR-25 | S-08 | Note with the address in the log |
| BR-26 | S-08, S-11, S-12 | "Opened <link name>" entries in the contact's log; open counts on the link (planned). Today: record a click by hand |
| BR-27 | S-13, S-08 | Sent email in the log, not editable |
| BR-28 | S-13 | Send disabled with reason; confirm for unsubscribed |
| BR-29 | S-13 | Send button disabled while sending |
| BR-30 | S-13 | Daily cap message |
| BR-31 | S-14 | Sender settings; "set who mail comes from" message |
| BR-32 | S-17 | Consent tickbox, hidden trap field |
| BR-33 | S-17 | Same thank-you for every address |
| BR-34 | S-17 | Confirm and undo on the unsubscribe page |
| BR-35 | S-16 | Consent note required |
| BR-36 | S-15 | Only Subscribed in the download |
| BR-37 | S-18, S-19 | Busy only, never event names |
| BR-38 | S-18 | Admin chooses the band calendar; no event shows the client's name |
| BR-39 | S-19 | Problem with Try again |
| BR-40 | S-20 | Amount field checks, whole dollars shown without cents |
| BR-41 | S-20 | Plan deposit and balance |
| BR-42 | S-20, S-03 | Status and payment chip on cards |
| BR-43 | S-20, S-09 | Mark paid with date in the Money panel; Follow-ups records today (UI-OPEN-06); delete blocked on received |
| BR-44 | S-09 | Payments list |
| BR-45 | S-09 | Testimonial to-do |
| BR-01 | All | Only the chosen band's data is ever shown |
| BR-02 | S-02 | Switcher lists only the person's bands |
| BR-06 | None | Set by command (no screen yet) |
| BR-46 | None | Import is command line; deferred: no screen planned |
| BR-47 | S-04 | A gig imported with a blank status says so on the gig |
| BR-48 | S-04 | Fee note shown when the imported fee was not a number |
| BR-49 | None | Deferred: logins are made by the import |
| BR-50 | None | Deferred: command line only |
| BR-51 | None | Deferred: repository rule |
| BR-52 | S-08 | Author shown on each log entry |
| BR-53 | None | Deferred: no agent screens |
| BR-54 | None | Deferred: operations only |
| BR-55 | None | Deferred: operations only |
| BR-56 | None | Deferred: operations only |
| BR-57 | S-01, S-22 | Same answer for every email; single-use link |
| BR-58 | S-21 | Add, edit, suspend, restore, send reset |
| BR-59 | S-21 | Agent shown as a role on the Users page; agents use the API |
