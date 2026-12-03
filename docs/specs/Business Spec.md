# GW-CRM — Business Spec v0.4

Status: Draft   ·   Owner: Ian   ·   Companions: Tech Spec v1.3, UI Spec v1.3

This is the authority for GW-CRM. It was written on 3 Dec 2026 when the project adopted the spec workflow, after phases 1 to 9 were already built. Its sources, in order of weight:

1. "GW-CRM Build Plan v2" (3 Nov 2026) and "CRM process - 1" (the lead process notes), both in the "Jane Blonde Agentic Band" Google Doc.
2. Decisions recorded after that: the import rules Ian confirmed on 5 Nov 2026, the email provider and calendar scope, and agent access on 10 Nov 2026 (see `docs/decisions.md`).
3. What was built. Where the build went further than, or against, sources 1 and 2, the item is marked **[as built, confirm]** and has a gap entry. Ian confirms or rejects each one before this spec moves to Approved.

Nothing here is new scope. A rule that no source states is not in this spec.

## Change log
| Version | Date | Change | IDs touched |
|---|---|---|---|
| 0.1 | 3 Dec 2026 | First version, rebuilt from Build Plan v2, the lead process notes, the decision log and the as-built code | All |
| 0.2 | 3 Dec 2026 | Fixes from spec-critique (`docs/reviews/business-spec-2026-12-03.md`): Operator and System actors; BR-03 allows disabled controls; glossary; BR-05, BR-12, BR-30, BR-32, BR-38, BR-42 now state the built behaviour exactly, with as-built values marked; BR-34 covers suppressed; BR-40 defines money amounts; BR-46 ties its figures to the 5 Nov export; BR-56 names Ian; reverse conditions for D-04, D-12, D-13. Open questions from the review recorded as G-16 to G-25 | D-04, D-12, D-13, BR-03, BR-05, BR-12, BR-30, BR-32, BR-34, BR-38, BR-40, BR-42, BR-46, BR-55, BR-56, G-16 to G-25 |
| 0.3 | 3 Dec 2026 | Ian's answers to the open gaps (DL-015 to DL-020): dedicated agent role (BR-59); any user can request a password reset (BR-57); admin Users page (BR-58); per-contact tracking of link opens (D-09, BR-24, BR-26 revised); client name in no calendar event (BR-38); read-only may share own calendar (BR-03); paid date can be any date (BR-43); pipeline stages to be revised (D-08, G-13). G-04, G-11, G-14, G-16 to G-25 closed; G-26 to G-30 opened | D-08, D-09, D-11, CAP-02, CAP-03, CAP-11, CAP-21, BR-03, BR-24, BR-26, BR-38, BR-43, BR-46, BR-52, BR-53, BR-57, BR-58, BR-59, G-02, G-04, G-11, G-13, G-14, G-16 to G-30 |
| 0.4 | 3 Dec 2026 | Fixes from the second spec-critique (`docs/reviews/critique-summary-2026-12-03b.md`) and Ian's acceptance of its proposed defaults (DL-021): agent cannot set a lead's budget (BR-59); a link needs a contact (BR-25); event title never the gig title (BR-38, G-30 closed); suspended login defined, and its reset requests answered as for an unknown email (BR-05, BR-57); operator creates agent logins (BR-58); what an open stores (BR-26); deposit rules stated (BR-41); archived contacts still block re-subscribing (BR-33); BR-11, BR-20, BR-32, BR-45 made testable; CAP-19 and CAP-23 actor is the Operator; new BR-60 (sessions), BR-61 (gigs on members' calendars), BR-62 (archiving a contact); new gaps G-31 (erasure), G-32 (archived contacts and email uniqueness) | CAP-16, CAP-19, CAP-23, BR-05, BR-11, BR-15, BR-20, BR-24, BR-25, BR-26, BR-32, BR-33, BR-38, BR-41, BR-45, BR-49, BR-57, BR-58, BR-59, BR-60, BR-61, BR-62, G-03, G-30, G-31, G-32 |

## 1. Purpose and users

GW-CRM is the CRM for two bands, Jane Blonde and the Goldfingers, and ROCKSOLID. It holds every lead, gig, contact and touch for each band, and keeps the two bands' data apart. It replaces the Fan, Gig and Venue screens of GW-GIG, the Bubble app, which keeps songs, setlists and the website.

Users:
- **Band admin** (Ian): works leads on a phone during calls, sets up the band, decides who can log in.
- **Band member**: works leads and gigs, logs calls and emails.
- **Read-only member** (GW-GIG "viewer"): sees the pipeline and contacts, changes nothing.
- **Fan or prospect** (no login): signs up for, or leaves, the band's email list on a public page.
- **Band Ops agent** (later): software that acts as a named service-account user. It drafts; a person approves anything that leaves the system.
- **Operator** (Ian today): has the database owner login and Railway access. Runs `create-user`, the import, migrations and deploys from a computer, outside the app.
- **System**: GW-CRM itself, acting on a person's save (for example adding the testimonial to-do, or keeping the calendar event in step). It never acts on a timer.

Success: no lead is dropped and every reply owed on a booking platform is sent on time. The first release is judged on speed of entering a lead and following it up, not on automation (Build Plan v2, self-critique). Measures are an open gap (G-08).

## 2. Decisions
| ID | Decision | Reason | Alternatives rejected | Reverse if |
|---|---|---|---|---|
| D-01 | GW-CRM is a standalone app with one tenant per band. It has no integration with GW-GIG. Gigs and contacts live only in GW-CRM | A second system of record syncing with GW-GIG is its own burden; GW-GIG privacy rules are not band-scoped | Extend GW-GIG with Bubble workflows (Build Plan v1, Track B) | A third band or a GigWorks product needs the CRM inside GigWorks |
| D-02 | Ian creates the two tenants. There is no self-serve band sign-up | Only two bands are planned | Self-serve, first user becomes admin | Other bands are planned |
| D-03 | A client who contacts both bands has a separate record in each band | Keeps each band's data private and the build simple | One shared contact | The bands want shared history for the same client |
| D-04 | The screens are a small web app. Phone use during a call is the main test | Leads arrive on a phone | A low-code tool over the database | Phone use stops being the main way leads are worked |
| D-05 | Import Jane Blonde gigs dated on or after 5 Nov 2024; undated gigs are not imported. Import rules are those Ian confirmed on 5 Nov 2026 (section 4, import rules) | Two years of history is enough; undated rows are mostly abandoned leads | All gigs; open gigs only | The bands need older gig history |
| D-06 | Email from GW-CRM is one-to-one: a person presses Send for every message, through SendGrid. Bulk email to fans is done outside GW-CRM from a consented export | GW-GIG already uses SendGrid; bulk sending needs campaign and complaint handling GW-CRM does not have | Export only (no sending); bulk campaigns from GW-CRM | The bands want campaigns sent from GW-CRM |
| D-07 | Availability comes from each person's own Google Calendar as busy times only, and confirmed gigs are added to a band calendar. Availability is not moved from GW-GIG | Google Calendar is already the band's system of record; members change nothing | Leave availability in GW-GIG only; an availability table in GW-CRM | Members will not connect calendars |
| D-08 | The pipeline has six stages: New, Evaluating, In conversation, Confirmed, Played, Lost. Postponed is a flag on Confirmed. Paid is a money status, not a stage. Asking for a testimonial is a to-do, not a stage. **Under revision: Ian will give a revised list of stages (G-13).** Until then the six stages stay as built | Matches GW-GIG's eight statuses folded to six; fewer moves per gig | The ten stages in Build Plan v2 (New, Evaluating, Pursue or Decline, Contacted, In conversation, Quoted, Confirmed, Played, Paid, Testimonial) | Ian needs to see Quoted or Paid as columns (G-13) |
| D-09 | Every tracking link is unique to one contact. When the contact opens it, GW-CRM records the open against that contact (and gig) and then sends them on to the page. The link holds an unguessable token, never the contact's name, email or id | Ian needs to know which contact opened a link, as in Build Plan v2 phase 4 and the lead process ("generate the unique tracking URL before you click Contact") | Anonymous UTM links with clicks counted by hand (built in phase 4, DL-007) | Contacts or the law require consent before an open is recorded |
| D-10 | Money is a fee, a deposit and balance plan, and payments a person marks paid. No invoices, ledger, tax or bank links | Clients pay by check or Venmo; GW-GIG's accounting tables were empty | A ledger; an invoicing tool | The bands want invoices from GW-CRM |
| D-11 | Agents are not part of the first release. When they come, each agent logs in as its own service-account user with a dedicated agent role. The role can make the updates an agent needs, which may be more than a member's, but it can never send anything or touch money. Nothing an agent drafts is sent without a person's approval | One way in for people and agents; the role, not the agent's own code, stops sends and money changes | A scoped API token (Build Plan v1); the member role (cannot be stopped from sending) | Session login proves unworkable for an agent |
| D-12 | The switch from GW-GIG is big-bang: on one day both bands stop entering fans and gigs in GW-GIG, the final export is imported, and nothing syncs back | Nothing syncs back, so running both would mean entering everything twice | A period of running both apps | A third band or a GigWorks product needs the CRM inside GigWorks (DL-001) |
| D-13 | Hosting is one Railway project: a Postgres database and one service | The rest of the band's stack is on Railway | Vercel plus a separate database host | Railway cannot meet backup or cost needs (DL-001) |

## 3. Capabilities
| ID | Capability | Actor | Outcome |
|---|---|---|---|
| CAP-01 | Sign in and choose the band to work in | Admin, member, read-only | The person works in one band at a time and can switch to another band they belong to |
| CAP-02 | Manage who can log in to a band and with which role | Admin | On a Users page the admin adds a login with a role, edits it, suspends or restores it, and sends a password reset. Planned; today the `create-user` command |
| CAP-03 | Reset a forgotten password | Any user | The person asks for a reset from the login page and sets a new password from the emailed link, without the admin. Planned, not built |
| CAP-04 | Enter a lead by hand with everything known about it | Admin, member | A gig at stage New with its lead details, contact and venue |
| CAP-05 | Work the gig pipeline | Admin, member (read-only views) | Each gig sits in one stage, ordered by what needs attention next, with warnings on the card |
| CAP-06 | Decide to pursue or decline a lead | Admin, member | The decision, its reason, credits spent and the band pitched are on the gig |
| CAP-07 | Keep contacts | Admin, member (read-only views) | One record per person per band, with roles, tags, company, local flag and their gigs |
| CAP-08 | Log every touch | Admin, member | Calls, voicemails, texts, emails, notes and to-dos are in one log on the contact and the gig |
| CAP-09 | See what to follow up and which replies are owed | Admin, member, read-only | Daily lists: replies owed, to follow up, payments |
| CAP-10 | Keep message templates | Admin, member | Decline, pitch and follow-up text per band, with placeholders |
| CAP-11 | Build a tracking link for a contact or gig | Admin, member | A link unique to the contact; every time they open it, the open shows on their record |
| CAP-12 | Send one email to one contact | Admin, member | The email goes out from the band's address and is saved in the log |
| CAP-13 | Join or leave the band's email list | Fan (no login) | Consent or unsubscribe is recorded in the right band |
| CAP-14 | Record and change email consent by hand | Admin, member | A contact's consent state is set, with where they agreed |
| CAP-15 | Export the consented email list | Admin, member | A file of subscribed people only, for bulk email outside GW-CRM |
| CAP-16 | Share busy times and add confirmed gigs to the band calendar | Each person; admin chooses the band calendar and whether gigs also go on members' own calendars | The band sees conflicts on a gig's date; confirmed gigs appear in the band calendar, and on members' calendars when the admin turns that on |
| CAP-17 | Track a gig's money | Admin, member (read-only views) | Fee, deposit and balance, payments received and what is still owed |
| CAP-18 | Ask for a testimonial after a gig | System, then admin or member | A to-do to ask the client, after the gig is played |
| CAP-19 | Import fans and gigs from GW-GIG once | Operator, from a computer; admin checks the result | The two bands' data is in GW-CRM by the rules in section 4 |
| CAP-20 | Keep a reference list of venues | Admin, member | Venues are picked or added from a gig. A venues screen is on hold (G-06) |
| CAP-21 | Let a Band Ops agent work as a service-account user | Agent, approved by admin | The agent creates and updates leads under its own name. Planned |
| CAP-22 | See both bands together | Admin of both bands | One combined view. Planned "later phase"; not defined (G-15) |
| CAP-23 | Run the system in production and switch from GW-GIG | Operator deploys and imports; admin decides go or no-go and signs off the cutover | GW-CRM is live on Railway, backed up, and GW-GIG no longer takes fans or gigs |

## 4. Business rules

Terms: an **open** lead is a gig at New, Evaluating or In conversation. A **booked** gig is Confirmed. A **closed** gig is Played or Lost. **Upcoming** means dated today or later, or not dated yet. A to-do is **finished** when it is ticked. A person is **suspended** in a band when its admin has suspended them (BR-58): they cannot work in that band. A **suspended login** is one suspended in every band it belongs to, or turned off by the Operator; it cannot sign in. Values marked **[as built, confirm]** come from the code, not from a source; G-16 asks Ian to confirm them.
| ID | Rule | Applies to | Testable statement |
|---|---|---|---|
| BR-01 | A person sees and changes only the data of the band they are working in. This holds even if the application has a bug | CAP-01, all | Given users in two bands, when a user of band A asks for any band B record by id, list or search, then nothing from band B is returned or changed |
| BR-02 | A person can work in a band only while they are a member of it. A role change or removal takes effect on their next request | CAP-01, CAP-02 | Given a member is removed from a band, when they make their next request, then it is refused |
| BR-03 | Read-only members can look but cannot change anything; edit controls are hidden or shown disabled. The one exception: they can connect their own calendar and choose which band may see their busy times (CAP-16) | All | Given a read-only member, when they try any create, edit, send, export or payment action, then it is refused and the screen offers no enabled edit control; when they share their own calendar, then it is accepted |
| BR-04 | Only an admin changes band settings (email sender, band calendar) and memberships | CAP-02, CAP-12, CAP-16 | Given a member who is not admin, when they change the email sender or the band calendar, then it is refused |
| BR-05 | A failed login gives the same answer for a wrong password, an unknown email and a suspended login, and login is limited to 10 tries a minute per IP address **[as built, confirm]**. The IP address is the caller's real address as seen by the hosting proxy; a caller cannot choose it | CAP-01 | Given the three failure cases, when each logs in, then the answer is the same; the eleventh try in a minute from one IP address is refused, even when the caller sends a different forwarded-for header each time |
| BR-06 | A password has at least 12 characters | CAP-01, CAP-02, CAP-03 | Given an 11-character password, when it is set, then it is refused |
| BR-07 | A gig is in exactly one of the six stages. Postponed is allowed only on Confirmed, and leaving Confirmed clears it | CAP-05 | Given a New gig, when it is set to postponed, then it is refused; given a postponed Confirmed gig moved to Played, then postponed is cleared |
| BR-08 | Every stage change is written to the gig's activity log | CAP-05 | Given a gig moved from New to Evaluating, then the log shows the move, who made it and when |
| BR-09 | A lost gig may carry a reason. The reason is cleared when the gig moves out of Lost | CAP-05 | Given a Lost gig with a reason, when it moves to Evaluating, then the reason is empty |
| BR-10 | Archiving a gig needs a second click to confirm. Archived gigs leave the pipeline and cannot have money changed | CAP-05, CAP-17 | Given an archived gig, then it is not on the pipeline and a payment change on it is refused |
| BR-11 | The pipeline answers "what needs me next": open stages show upcoming dates first, soonest at the top, then undated leads, with past-dated leads folded away; Confirmed shows past gigs first so they get marked Played; Played and Lost show the 8 with the latest gig dates, newest first, with the rest behind Show all | CAP-05 | Given open leads dated next week, tomorrow and undated, then the order is tomorrow, next week, undated; given 9 Played gigs, then the one with the oldest date is hidden until Show all |
| BR-12 | A gig card warns when: it is postponed; a booked, not postponed gig's date has passed (Played?); an open lead's date has passed (Past date); an upcoming booked gig has no date, start time, contact, or fee or fee note (Missing details); a reply is owed or overdue; a follow-up is due | CAP-05, CAP-09 | Given a Confirmed, not postponed gig dated yesterday, then its card shows Played? |
| BR-13 | A lead records: where it came from (platform) and its address, event type, indoor or outdoor, hours, budget, whether the phone is verified, credits spent, drive miles, which band was pitched, the decision (pursue or decline) and the decline reason | CAP-04, CAP-06 | Given a new lead with each field filled, when it is saved and reopened, then every field is as entered |
| BR-14 | A single request is pitched to one band, not both. The lead records which band was pitched | CAP-06 | Given a lead, then it holds one band pitched value |
| BR-15 | A contact's email is unique within a band among contacts that are not archived **[as built, confirm: G-32]**; the same email may exist in the other band | CAP-07, D-03 | Given a contact with an email in band A, when a second is added with it in band A, then it is refused; in band B, then it is accepted |
| BR-16 | A contact can hold many roles (booking manager, organizer, client, sound, musician, band member, venue staff, other) and free tags | CAP-07 | Given a contact, when two roles are added, then both show |
| BR-17 | A contact whose email is unsubscribed, bounced or suppressed shows a Do not email warning | CAP-07, CAP-12 | Given a bounced contact, then the list shows Do not email |
| BR-18 | The log has six kinds: call, voicemail, text, email, note, to-do. Only a to-do has a due date and can be ticked done | CAP-08 | Given a note, when a due date is set, then it is refused |
| BR-19 | A note on a gig also shows on the gig contact's log | CAP-08 | Given a gig with a contact, when a note is logged on the gig, then it shows on the contact |
| BR-20 | Follow-ups shows three lists: replies owed (gigs with a reply-by date), to follow up (open to-dos and gigs with a next action date), and payments (CAP-17). Overdue rows say by how long. Finished to-dos, closed gigs and archived gigs are left out | CAP-09 | Given a gig with a reply-by date of yesterday, then it is under replies owed, marked overdue by 1 day; given the same gig marked Lost, then it is not listed |
| BR-21 | Nothing is sent automatically. Follow-ups are reminders and drafts; a person sends every message | CAP-09, CAP-12, CAP-21 | Given a due follow-up, then no message is sent until a person presses Send |
| BR-22 | Template names are unique within a band. Placeholders {first_name}, {name}, {band} and {gig} fill in when used | CAP-10 | Given a template "Decline - budget", when another with the same name is added in the band, then it is refused |
| BR-23 | A tracking link accepts only http and https addresses. Any utm_ value already on it is replaced; other parameters and the fragment are kept; values are lower-cased and made link-safe | CAP-11 | Given `https://x.com/?utm_source=old&a=1#f`, when tagged, then `a=1` and `#f` are kept and `utm_source` is the new value |
| BR-24 | A tracking link holds an unguessable token that GW-CRM maps to one contact. The address never contains the contact's name, email or id, and the campaign is never filled in from the gig or client | CAP-11, D-09 | Given a link built for a contact, then the address holds no name, email or id, and two contacts get different tokens |
| BR-25 | A link always belongs to one contact. Building one for a gig uses the gig's contact, and is refused when the gig has no contact. Building a link records it on the contact (and gig) and adds a note with the address to the log | CAP-11 | Given a link built for a gig, then the gig's log shows a note with the address; given a gig with no contact, then building a link is refused |
| BR-26 | Every open of a contact's tracking link is recorded automatically against that contact (and gig), shown in their activity log with the time, and counted on the link. An open stores only its time and the link; it is kept as long as the contact. Then the person is sent on to the page | CAP-11, D-09 | Given a link built for a contact, when it is opened twice, then the contact's log shows two opens and the browser lands on the page each time; the stored open holds no IP address or browser details |
| BR-27 | A person presses Send for every email. The message is saved in the log exactly as sent, with the provider's id, and cannot be edited afterwards | CAP-12 | Given a sent email, when someone edits its log entry, then it is refused |
| BR-28 | An email is refused when the contact has no address, the address bounced or is suppressed, or a placeholder is unfilled. An unsubscribed contact is emailed only after an explicit confirm | CAP-12 | Given an unsubscribed contact, when Send is pressed without confirm, then nothing is sent |
| BR-29 | The same send request never sends twice, even when repeated or sent twice at once | CAP-12 | Given one request sent twice at the same moment, then one email goes out |
| BR-30 | Each band sends at most a set number of emails in 24 hours: 200 unless the environment sets another number **[as built, confirm]** | CAP-12 | Given the cap reached, when another is sent, then it is refused |
| BR-31 | Email goes from the band's own sender address, set by an admin, with open and click tracking turned off. Without a configured provider, production refuses to send | CAP-12, BR-04 | Given no sender set, when Send is pressed, then it is refused |
| BR-32 | The public sign-up is single opt-in with a consent tickbox, and has a hidden trap field, a fill time of at least 3 seconds and at most 2 hours, and rate limits of 5 sign-ups a minute and 60 other public requests a minute per IP address (as in BR-05) **[as built, confirm]**. The consent wording is recorded | CAP-13 | Given a form sent within 3 seconds of loading, then nobody is subscribed; the sixth sign-up in a minute from one IP address is refused |
| BR-33 | A form never re-subscribes someone who unsubscribed, bounced or is suppressed, including when that contact has since been archived, and answers the same whether or not the address is already on the list | CAP-13 | Given an unsubscribed contact, when they submit the form, then their status stays unsubscribed and the page says the same as for a new address; given the same contact archived, then the form still subscribes nobody |
| BR-34 | Every unsubscribe link is unique to the contact, signed, and never expires. It unsubscribes only on confirm, and can be undone from the same link. Using the link never changes a bounced or suppressed status, and never makes such a person subscribed | CAP-13 | Given an edited link, then it is refused; given a valid link visited, then nothing changes until confirm; given a bounced contact who confirms unsubscribe and then presses undo, then the status is still bounced |
| BR-35 | Consent changed by hand needs an email address and a note of where they agreed | CAP-14 | Given a contact set to subscribed with no consent note, then it is refused |
| BR-36 | The export holds only people with a subscribed record, each with their own unsubscribe link, and only admins and members can export | CAP-15 | Given one subscribed and one unsubscribed contact, then only the first is in the export |
| BR-37 | Each person connects their own calendar and chooses which of their calendars each band may check. The band sees only busy times, never event names | CAP-16 | Given a shared calendar with an event "Doctor", then the band sees busy at that time and not the word Doctor |
| BR-38 | A gig has one event in the band calendar while it is (Confirmed and not postponed, or Played) and dated and not archived. The event is kept in step with the gig and removed otherwise. There is no event while the admin has not chosen a band calendar. Fees, notes and the client's name never go in any event, in the band calendar or a member's own; the client's name is kept only on the gig record. The event title is the band, the event type and the venue, never the gig title | CAP-16 | Given a Confirmed gig moved to Lost, then its event is removed; given a Confirmed gig titled "Smith wedding" with a client, then neither the event title nor any other event text holds the gig title or the client's name |
| BR-39 | A calendar problem never stops a gig being saved. It shows on the gig with a Try again button | CAP-16 | Given Google is failing, when a gig is confirmed, then the gig saves and shows the problem |
| BR-40 | A money amount is a gig's fee quoted, a lead's budget or a payment. Each has at most 8 digits and 2 decimals; a payment is greater than zero, a fee or budget is zero or more **[as built, confirm]**. All money is held and summed as exact decimals, never floating point | CAP-17 | Given 0.1 + 0.2 in payments, then the total is exactly 0.30; given a fee of 1500.005, then it is refused |
| BR-41 | Plan deposit and balance needs a fee and no existing payments, takes a deposit of 1 to 99 percent **[as built, confirm]**, rounds the deposit to the nearest cent once (half away from zero), and makes the balance the remainder, so the two always add up to the fee | CAP-17 | Given a fee of 1,001.01 and 33%, then the deposit is 330.33 and the balance 670.68; given a gig with a payment already, then planning is refused |
| BR-42 | A gig's payment state is No fee, Unpaid, Part paid, Paid or Overpaid. With no fee, payments received are compared with the payments planned. A note shows when planned payments do not match the fee | CAP-17 | Given a fee of 2,000 and 500 received, then the state is Part paid |
| BR-43 | A person marks each payment paid, with the date received, which can be any date; nothing is guessed from a bank. A received payment cannot be removed until it is marked not paid, and both marks are logged | CAP-17, D-10 | Given a received payment, when it is deleted, then it is refused |
| BR-44 | Follow-ups lists unpaid payments with a due date, and Played gigs that still owe money | CAP-17, CAP-09 | Given a Played gig with a fee and no payment, then it is listed as owed |
| BR-45 | Marking a gig Played adds one to-do, due two days after it is marked Played, to ask the contact for a testimonial, once per gig however often the stage changes. A gig with no contact gets no to-do | CAP-18 | Given a gig moved to Played, back and to Played again, then there is one testimonial to-do, due two days after the first move |
| BR-46 | The import takes only Jane Blonde and ROCKSOLID; Jane Blonde gigs dated on or after 5 Nov 2024 (undated ignored); leaves out deleted and unsubscribed fans; merges fans with the same email; copies RockSolid-flagged fans into ROCKSOLID as contacts only; a gig with no linked contact gets one made from its booking name, email and phone | CAP-19, D-05 | Given the export, then counts for the 5 Nov 2026 export match its figures (1,274 fans kept, 27 merged groups, 37 copied, 82 gigs, 15 undated, 129 venues; 22 band memberships making 15 logins, from the 10 Nov build plan) |
| BR-47 | Import maps GW-GIG statuses to stages: PITCH to New, ON THE LIST to Evaluating, IN-PROCESS to In conversation, CONTRACTED to Confirmed, PERFORMED to Played, POSTPONED to Confirmed flagged postponed, CANCELED to Lost (reason canceled), LOST to Lost, blank to New flagged for review | CAP-19 | Given a POSTPONED gig, then it lands Confirmed with postponed set |
| BR-48 | Import fees: a plain-number Fee-Quote goes to the fee, anything else to the fee note as typed. A numeric Fee-Paid becomes one payment dated on the gig, or today for a future gig, never in the future, and is flagged for a hand check. A blank Fee-Paid is read as neither paid nor unpaid | CAP-19 | Given Fee-Quote "$1,500 + travel", then the fee is empty and the note holds the text |
| BR-49 | Import logins come only from ACTIVE band members and have no password; each person sets one with a password reset (BR-57) before they first sign in. ADMIN becomes admin, MEMBER member, VIEWER read-only | CAP-19 | Given an inactive band member, then no login is made |
| BR-50 | The import has a dry run that writes nothing; loading needs an explicit yes and names the database it will write to; a second load adds nothing; it compares its counts with the plan and reports each difference | CAP-19 | Given a load run twice, then the second adds no rows |
| BR-51 | GW-GIG exports and import reports hold personal data and are never stored in the code repository | CAP-19 | Given a CSV or import report in the working folder, then git ignores it |
| BR-52 | An agent logs in as its own service-account user with a band membership, with the agent role (BR-59), and everything it writes is attributed to it | CAP-21, D-11 | Given an agent creates a contact, then the contact shows the agent's user as its creator |
| BR-53 | Nothing an agent drafts leaves the system without a person's approval. The agent role is refused on every send | CAP-21, D-11, BR-21, BR-59 | Given the agent's login, when it tries to send an email, then it is refused |
| BR-54 | Production data is backed up automatically, and a restore has been tested before cutover | CAP-23 | Given a backup, when it is restored to a scratch database, then the app runs on it |
| BR-55 | On the switch day: both bands stop entering fans and gigs in GW-GIG, a final export is kept as the backup, the import is run and every difference from the plan figures is explained and accepted by Ian (G-18), and the spot checks pass, before go-live, the website subscribe link is changed to GW-CRM, and GW-GIG's fan, gig and venue screens are hidden | CAP-23, D-12 | Given cutover day, then each step is ticked with its evidence before go-live is declared |
| BR-56 | Ian makes a go or no-go decision 48 hours after go-live, and GW-GIG data is kept unchanged for the rollback window | CAP-23, G-03 | Given go-live, then a written go or no-go signed by Ian exists by hour 48 |
| BR-57 | Any user can ask for a password reset from the login page by giving their email. The answer is the same whether or not that email has a login; nothing is sent to an unknown email or a suspended login. The emailed link works once and expires (G-27), and the new password follows BR-06 | CAP-03 | Given an unknown email or a suspended login, then the page says the same as for a known one and no email is sent; given a used link, then it is refused |
| BR-58 | An admin manages the band's logins on a Users page: add a login with the admin, member or read-only role, change the role, suspend or restore it, and send a password reset. Agent logins are created only by the Operator (a gated action). A suspended person cannot work in that band and loses access to it on their next request; a person suspended in every band cannot sign in. An admin cannot suspend themselves or remove or demote the band's last admin (G-29) | CAP-02, BR-02, BR-04 | Given an admin suspends a member, when the member makes their next request, then it is refused; given restore, then they can sign in again; given the band's only admin, when they suspend themselves, then it is refused |
| BR-59 | The agent role can create and update contacts, gigs and activity (and any further updates named for that agent, G-26), but it can never send email, export the email list, create, change or mark payments, or change a gig's fee quoted, fee note or a lead's budget. Every change it makes is attributed to it | CAP-21, D-11 | Given the agent role, when it changes a gig's stage, then it is accepted and shows the agent as the one who changed it; when it plans a payment, sets a budget or sends an email, then it is refused |
| BR-60 | A session lasts 14 days from its last use **[as built, confirmed: G-16]**; after that the person signs in again | CAP-01 | Given a session last used 15 days ago, when it makes a request, then it is refused |
| BR-61 | An admin can choose that confirmed gigs also go on the own calendars of members who share one, as a guest entry with no invitation email. The same rules as BR-38 apply to what the entry holds | CAP-16 | Given the option on and a member sharing a calendar, when a gig is Confirmed, then the member's calendar shows the event and no email is sent |
| BR-62 | Archiving a contact needs a second click to confirm. An archived contact leaves the contact list and search; it cannot be restored on screen (the Operator can restore it). Its consent status still counts (BR-33) | CAP-07 | Given an archived contact, then it is not in the contact list or search |

## 5. Out of scope
- Songs, setlists and the website: stay in GW-GIG.
- Invoices, a ledger, tax, bank links (D-10).
- Bulk email campaigns sent from GW-CRM (D-06).
- Self-serve sign-up for new bands (D-02).
- The Band Ops agents themselves, which live in Paperclip. GW-CRM only gives them a way in (CAP-21).
- Lead intake from Gmail and booking platforms, pursue-or-decline recommendations and contact research: these are agent work, set aside.
- GW-GIG clean-up (privacy rules, unused tables, broken workflows): done in Bubble, not in this repo.

## Appendix A — Gap register
Unknowns and assumptions. Every open gap has an owner and a default assumption.
| ID | Gap | Default assumption | Owner | Status |
|---|---|---|---|---|
| G-01 | Credit price ($180 per credit may be a transcription error) and whether free leads ever convert | Credits spent are recorded per lead; no cost rule is built | Ian | Open |
| G-02 | Analytics tool for what visitors do on the band's site after opening a link | Opens are recorded by GW-CRM (BR-26); nothing beyond that | Ian | Open |
| G-03 | Cutover date and rollback window, and what a rollback does with records created in GW-CRM after the switch | 30-day rollback window (Build Plan v2 recommendation); a rollback re-enters new leads and gigs in GW-GIG by hand; date not set | Ian | Open |
| G-04 | Whether `member` is narrow enough for an agent | Answered 3 Dec 2026: a dedicated agent role that can never send or touch money (D-11, BR-59, DL-015) | Ian | Closed |
| G-05 | Build Plan v2 phase 2 asks for an audit log of every write. Built: creator and time on records, and stage changes in the log | Creator, timestamps and stage-change log are enough for the first release | Ian | Open |
| G-06 | Whether venues will be used at all | No venues screen; venues are picked and added from a gig | Ian | Open |
| G-07 | Lead checks Ian does by head: $2,000 floor, drive distance from Sacramento, corporate versus private, pull-through, lineup availability. Build Plan v2 proposes a distance lookup button and a rules screen later | Fields on the lead only (budget, drive miles, event type); no lookup and no rule | Ian | Open |
| G-08 | Success measures (Build Plan v2 suggests response time, lead-to-booking rate, credits per booking) | None measured | Ian | Open |
| G-09 | GW-GIG checks before cutover: privacy test with a second band's login, key rotation, what the subscribe page does, anything else that creates fans or gigs | Must be done before cutover (BR-55) | Ian | Open |
| G-10 | Per-account login lockout | Only the per-address limit of BR-05 | Ian | Open |
| G-11 | How password reset works (CAP-03) | Answered 3 Dec 2026: any user can request a reset by email (BR-57); an admin can also send one (BR-58) (DL-016) | Ian | Closed |
| G-12 | Time zone of GW-GIG export times | America/Los_Angeles | Ian | Closed: assumed, recorded in the import report |
| G-13 | The pipeline stages (D-08). Ian will revise the stages and give an updated list | The six built stages stay until the list arrives; no stage work is planned before it | Ian | Open: list to come |
| G-14 | Anonymous links or per-contact tracking | Answered 3 Dec 2026: track every contact who opens a link (D-09, BR-24, BR-26, DL-017) | Ian | Closed |
| G-15 | What the combined view of both bands (CAP-22) shows | Not built | Ian | Open |
| G-16 | Values taken from the code that no source states: 10 logins a minute per IP address (BR-05), 12-character password (BR-06), latest 8 on Played and Lost (BR-11), testimonial to-do 2 days out (BR-45), 200 emails a day (BR-30), form fill time 3 seconds to 2 hours (BR-32), sessions last 14 days from last use, fee or budget may be zero (BR-40) | Answered 3 Dec 2026: keep all the built values (DL-020) | Ian | Closed |
| G-17 | How a member is removed or a login disabled. `create-user` can only add or update | Answered 3 Dec 2026: an admin Users page to add, edit, suspend and send a password reset (BR-58, DL-016) | Ian | Closed |
| G-18 | What "counts match" means for the final cutover export, whose figures will differ from the 5 Nov export | Answered 3 Dec 2026: accepted as the default (DL-020) | Ian | Closed |
| G-19 | Not in any source: an admin can also put confirmed gigs on the calendars of members who share one (as invitations), and the event names the client | Answered 3 Dec 2026: keep the option, but the client's name goes in no calendar event; it stays only on the gig record (BR-38, DL-018) | Ian | Closed |
| G-20 | Not in any source: the link builder fills the campaign from the gig title and suggests a client surname ("smith-wedding"), which can put a person's name in a link against BR-24 | Answered 3 Dec 2026: a defect; the campaign is never taken from the gig title (BR-24, plan step A3) | Ian | Closed |
| G-21 | Not in any source: a read-only member can connect and share their own calendar, against BR-03 | Answered 3 Dec 2026: allowed (BR-03) | Ian | Closed |
| G-22 | Not in any source: calendar set-up is hidden on phones | Answered 3 Dec 2026: computer only (DL-020) | Ian | Closed |
| G-23 | Not in any source: a payment's paid date may be up to 2 days in the future | Answered 3 Dec 2026: a paid date can be any date (BR-43, plan step A10) | Ian | Closed |
| G-24 | Not in any source: the import makes a contact from a gig's booking name, email and phone when no contact is linked | Answered 3 Dec 2026: keep (BR-46) | Ian | Closed |
| G-25 | GW-CRM runs as one server process: rate limits, the calendar lock and the Google token cache are held in memory | Answered 3 Dec 2026: one process (DL-020) | Ian | Closed |
| G-26 | Which updates, beyond a member's, each agent needs (D-11, BR-59) | Same writes as a member, minus sending and money; extra rights are named for each agent before it gets a login | Ian | Open |
| G-27 | How long a password reset link lasts, and whether a reset signs the person out elsewhere | One hour, single use; a reset ends the person's other sessions | Ian | Open |
| G-28 | Email security scanners and link previews can open a link before the person does, so some recorded opens are not the contact | Every open is recorded and shown; nothing is filtered | Ian | Open |
| G-29 | Guarding against locking a band out: can an admin suspend themselves, or remove the band's last admin? | Neither is allowed | Ian | Open |
| G-30 | A calendar event's title is the gig title, which is often written with the client's name ("Smith wedding"), so BR-38 can still be broken by the title | Answered 3 Dec 2026: the title is the band, event type and venue, never the gig title (BR-38, DL-021) | Ian | Closed |
| G-31 | Erasing a contact's personal data when they ask | The Operator erases it in the database on Ian's written request; no screen | Ian | Open |
| G-32 | Whether a contact's email must be unique among archived contacts too (BR-15) | No: only among contacts that are not archived, but an archived contact's consent still counts (BR-33) | Ian | Open |

## Appendix B — Traceability
Each capability is implemented in the Tech Spec and shown in the UI Spec. The full mapping to code and tests is in the Tech Spec, Appendix A, and to screens in the UI Spec, Appendix A. Kept honest by `python3 .spec/trace_check.py`.
| ID | Tech Spec | UI Spec |
|---|---|---|
| CAP-01 | Tenancy and security; API, Login | S-01 Login, S-02 Band picker |
| CAP-02 | T-05 | S-21 Users (planned) |
| CAP-03 | T-05 | S-22 Password reset (planned) |
| CAP-04, CAP-05, CAP-06 | API, Gigs | S-03 Pipeline, S-04 Gig drawer, S-05 New gig |
| CAP-07 | API, Contacts | S-06 Contacts, S-07 Contact drawer |
| CAP-08 | API, Activity | S-08 Activity log |
| CAP-09 | API, Activity (`/api/followups`) | S-09 Follow-ups |
| CAP-10 | API, Templates | S-10 Templates |
| CAP-11 | Tracking links | S-11 Links, S-12 Link builder |
| CAP-12 | Email | S-13 Email composer, S-14 Email settings |
| CAP-13, CAP-14, CAP-15 | API, Public and Subscribers | S-15 Subscribers, S-16 Consent panel, S-17 Public pages |
| CAP-16 | Google Calendar | S-18 Calendar dialog, S-19 Calendar panel |
| CAP-17, CAP-18 | Money | S-20 Money panel, S-09 Follow-ups |
| CAP-19 | Import | None (command line) |
| CAP-20 | API, Venues | S-05 New gig (venue search) |
| CAP-21 | Agent access | None |
| CAP-22 | T-08 | Not built |
| CAP-23 | Deployment | None |
