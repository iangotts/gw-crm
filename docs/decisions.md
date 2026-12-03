# Decision log

Append only. Newest at the bottom. Never edit an old entry; supersede it with a new one.

DL-001 to DL-010 were written on 3 Dec 2026 from earlier records (Build Plan v2, the 10 Nov build plan, the 10 Nov drift report and the tech spec), so they keep their original dates. Entries marked "Accepted (as built, confirm)" record what the code does where no earlier record shows Ian chose it; each has a gap in the Business Spec and stays provisional until Ian answers it.

## DL-001 — GW-CRM is a standalone multi-tenant app, separate from GW-GIG
- Date: 3 Nov 2026 (Build Plan v2)
- Status: Accepted
- Context: Build Plan v1 leaned towards extending GW-GIG (Bubble) with workflows. The GW-GIG export showed its privacy rules are not band-scoped and that none of its workflows touch leads, gigs or payments.
- Decision: New app, one tenant per band, no integration with GW-GIG. Ian creates the two tenants. A client who contacts both bands has a record in each. Screens are a small web app tested on a phone. Big-bang cutover. Hosted on Railway.
- Alternatives considered: Extend GW-GIG; low-code screens; self-serve tenants; a shared contact across bands; running both apps in parallel.
- Affects IDs: D-01, D-02, D-03, D-04, D-12, D-13
- Reverse if: A third band or a GigWorks product needs the CRM inside GigWorks.

## DL-002 — Import rules from GW-GIG
- Date: 5 Nov 2026 (confirmed by Ian)
- Status: Accepted
- Context: Build Plan v2 decision 1 recommended open gigs plus the last two years.
- Decision: Only Jane Blonde and ROCKSOLID. Jane Blonde gigs dated on or after 5 Nov 2024; undated gigs ignored. Deleted and unsubscribed fans left behind; duplicate emails merged; RockSolid-flagged fans also copied to ROCKSOLID as contacts only. Status-to-stage table and fee rules as in the Business Spec. Logins from ACTIVE band members only, without passwords. Export times read as America/Los_Angeles.
- Alternatives considered: All gigs; open gigs only.
- Affects IDs: D-05, BR-46, BR-47, BR-48, BR-49, BR-50, G-12
- Reverse if: The bands need older history or the undated leads.

## DL-003 — One-to-one email through SendGrid; bulk email by export
- Date: by 10 Nov 2026 (build plan, "Decided since the last version")
- Status: Accepted
- Context: Build Plan v2 decision 2 recommended export first, sending later.
- Decision: A person sends one email at a time from GW-CRM through SendGrid. Bulk email to fans stays outside GW-CRM, from the consented export.
- Alternatives considered: Export only; bulk campaigns from GW-CRM.
- Affects IDs: D-06, CAP-12, CAP-15
- Reverse if: The bands want campaigns sent from GW-CRM.

## DL-004 — Google Calendar: busy times only, plus confirmed gigs
- Date: by 10 Nov 2026 (build plan, "Decided since the last version")
- Status: Accepted
- Context: Build Plan v2 decision 5 recommended leaving availability in GW-GIG at cutover.
- Decision: Each person shares busy times from their own Google Calendar per band; confirmed gigs are added to a band calendar the admin chooses. Fees and notes never go in events.
- Alternatives considered: Availability in GW-GIG; an availability table in GW-CRM.
- Affects IDs: D-07, CAP-16, BR-37, BR-38, BR-39
- Reverse if: Members will not connect calendars.

## DL-005 — Money without a ledger
- Date: by 10 Nov 2026 (phase 8)
- Status: Accepted
- Context: Build Plan v2 gap 17; clients pay by check or Venmo; GW-GIG's accounting tables were empty.
- Decision: Fee, deposit and balance plan, payments marked paid by a person. No invoices, ledger, tax or bank links.
- Alternatives considered: Ledger table; invoicing tool.
- Affects IDs: D-10, CAP-17, BR-40 to BR-44
- Reverse if: The bands want invoices from GW-CRM.

## DL-006 — Six pipeline stages instead of ten
- Date: by 10 Nov 2026 (as built in phase 1, migration 0004)
- Status: Accepted (as built, confirm: G-13)
- Context: Build Plan v2 listed ten stages including Pursue or Decline, Contacted, Quoted, Paid and Testimonial. Migration 0004 folded GW-GIG's eight statuses into six, with postponed as a flag; Paid became the money status and the testimonial a to-do.
- Decision: New, Evaluating, In conversation, Confirmed, Played, Lost; postponed flag on Confirmed.
- Alternatives considered: The ten stages of Build Plan v2.
- Affects IDs: D-08, BR-07, BR-47, G-13
- Reverse if: Ian needs Quoted or Paid as columns.

## DL-007 — Anonymous UTM links instead of per-contact tracking URLs
- Date: by 10 Nov 2026 (as built in phase 4)
- Status: Accepted (as built, confirm: G-14)
- Context: Build Plan v2 phase 4 and the lead process ask for a unique tracking URL per contact, with opens written to the activity log. Phase 4 built UTM tagging with no contact identifier and manual click counts.
- Decision: A link names the band, the medium and the campaign, never the person. Clicks are recorded by hand until an analytics tool is chosen.
- Alternatives considered: Per-contact token URLs with automatic open logging.
- Affects IDs: D-09, BR-23 to BR-26, G-02, G-14
- Reverse if: Ian needs to know which person opened a link.

## DL-008 — Brand palette moved to indigo and purple; dark primary buttons
- Date: by 10 Nov 2026 (UI review)
- Status: Accepted
- Context: The ZenAlpha Regal Logic style guide makes primary buttons gold with dark text, and its colour table was empty.
- Decision: Deep indigo header and primary buttons at Ian's request; gold as the main accent; purple for secondary controls. Stage colours kept as first chosen.
- Alternatives considered: Gold primary buttons per the guide.
- Affects IDs: UI Spec visual language; UI-OPEN-03
- Reverse if: The style guide is updated.

## DL-009 — Agents log in as service-account users
- Date: 10 Nov 2026
- Status: Accepted
- Context: Build Plan v1 planned a scoped API token for Paperclip agents. The API has cookie sessions only.
- Decision: Each agent is an ordinary user with a membership in each band it works for, its password stored as a Paperclip secret. Never admin. The narrowest existing role is `member`, which can send email and change payments, so whether a dedicated agent role is needed is open.
- Alternatives considered: Scoped API token.
- Affects IDs: D-11, CAP-21, BR-52, BR-53, G-04
- Reverse if: Session login proves unworkable for an agent.

## DL-010 — Specs brought in line with the code after the 10 Nov drift report
- Date: 10 Nov 2026
- Status: Accepted; the practice is superseded by DL-011
- Context: Phases 5 to 9 were built before the design documents described them.
- Decision: All three design documents were updated to match the code.
- Alternatives considered: Change the code to match the documents.
- Affects IDs: None (no IDs existed then)
- Reverse if: Not applicable.

## DL-011 — Adopt the spec workflow
- Date: 3 Dec 2026
- Status: Accepted
- Context: Phases 1 to 9 are built and the remaining work (cutover, agent access, password reset, browser tests) needs the same rigour. There was no Business Spec in the repo, no stable requirement IDs, and DL-010 shows specs had followed code.
- Decision: Install spec (`.spec/`). Write the Business Spec v0.1 as the authority from Build Plan v2, the lead process notes and this log, marking as-built choices for confirmation. Move the design documents to `docs/specs/` as Tech Spec and UI Spec v1.0 with traceability, and the build plan to `docs/plan.md`. Retire `docs/designs/SITEMAP.md` and the EGM drift command in favour of `spec-check` and `spec-drift`. All three specs and the plan start as Draft; Ian approves them. From now on specs change before code (constitution 3.1).
- Alternatives considered: Keep the EGM design documents; write specs only for new work.
- Affects IDs: All
- Reverse if: The workflow costs more than it saves after the cutover.

## DL-012 — Calendar token reads use the owner connection
- Date: 3 Dec 2026 (recorded; built in phase 7)
- Status: Accepted
- Context: The README and Tech Spec said only sessions, migrations, the seed and the import use `withSystem`. `src/calendar.ts` also uses it, to read and mark a person's encrypted Google refresh token, which the `crm_app` role is not allowed to read.
- Decision: Keep it. The documents now name every `withSystem` caller, and constitution 8.2 lists them.
- Alternatives considered: Give `crm_app` access to `refresh_token_enc` through a SECURITY DEFINER function.
- Affects IDs: BR-37, BR-01
- Reverse if: A review finds the owner connection used for anything other than the token.

## DL-013 — Venues screen on hold
- Date: by 10 Nov 2026 (build plan)
- Status: Accepted
- Context: Build Plan v2 phase 3 included a venues screen. It is unclear whether venues will be used.
- Decision: No venues screen; venues are picked and added from a gig.
- Alternatives considered: Build the screen in phase 3.
- Affects IDs: CAP-20, G-06
- Reverse if: Ian decides venues are needed.

## DL-014 — Outcome of the first spec-critique
- Date: 3 Dec 2026
- Status: Accepted
- Context: Fresh-context reviews of the Business, Tech and UI specs and the plan (`docs/reviews/*-2026-12-03.md`) returned PASS WITH FIXES with no blockers. Ian approved fixing the spec wording errors and adding the defects to the plan.
- Decision: Wording errors fixed (Business Spec v0.2, Tech Spec v1.1, UI Spec v1.1, plan revision b). Defects found in the code are not fixed in specs: each is a T- or UI-OPEN entry and a plan step A1 to A8, built only after the specs are approved. Behaviour that no source states is recorded as gaps G-16 to G-25 with defaults, for Ian to confirm. The Origin check trade-off is ADR-08.
- Alternatives considered: Change the specs to match the code (rejected: constitution 7.2, code is lowest in precedence); fix the code now (rejected: specs are not approved and specs change before code).
- Affects IDs: BR-03, BR-05, BR-10, BR-12, BR-20, BR-24, BR-30, BR-31, BR-32, BR-33, BR-34, BR-38, BR-40, BR-42, BR-43, BR-46, BR-55, BR-56, G-16 to G-25
- Reverse if: Not applicable.

## DL-015 — A dedicated agent role
- Date: 3 Dec 2026 (Ian, answer to G-04)
- Status: Accepted; supersedes the open question in DL-009 (agents still log in as service-account users)
- Context: An agent logging in as a `member` could send email and change payments. An agent may also need more rights than a member to run updates.
- Decision: Add an `agent` role. It can create and update contacts, gigs and activity. It can never send email, export, change payments or the fee quoted. Any extra rights are listed in BR-59 once G-26 is answered.
- Alternatives considered: Use `member` and rely on the agent's own approval gates; give agents admin.
- Affects IDs: D-11, CAP-21, BR-52, BR-53, BR-59, T-04, G-04, G-26
- Reverse if: The role blocks work an agent must do and G-26 cannot cover it.

## DL-016 — Self-service password reset and an admin Users page
- Date: 3 Dec 2026 (Ian, answers to G-11 and G-17)
- Status: Accepted
- Context: Passwords could only be set by the operator in SQL or with `create-user`; there was no way to suspend or remove a person.
- Decision: Any user can ask for a reset link by email (BR-57). Admins get a Users page to add, edit, suspend and restore people and send a reset (BR-58). Defaults to confirm: reset link lasts 1 hour, is single use and ends other sessions (G-27); an admin cannot suspend themselves or remove the last admin (G-29).
- Alternatives considered: Operator-only resets; invite links only.
- Affects IDs: CAP-02, CAP-03, BR-06, BR-57, BR-58, T-05, UI-OPEN-02, G-11, G-17, G-27, G-29
- Reverse if: Not applicable.

## DL-017 — Per-contact tracking links
- Date: 3 Dec 2026 (Ian, answer to G-14)
- Status: Accepted; supersedes DL-007
- Context: Phase 4 built anonymous UTM links. Ian needs to know which contact opened a link, as the lead process asks.
- Decision: Each link sent to a contact gets an unguessable token (`/l/<token>`). Opening it records the open on the contact and the gig and redirects with the UTM values. The address never holds a name, email or id (BR-24). Design in Tech Spec ADR-09. Whether opens by mail scanners are filtered is G-28.
- Alternatives considered: Keep anonymous UTM links; an outside analytics tool.
- Affects IDs: D-09, CAP-11, BR-24, BR-26, T-20, ADR-09, G-14, G-28
- Reverse if: Contacts complain, or the opens prove unreliable.

## DL-018 — The client's name lives only on the gig record
- Date: 3 Dec 2026 (Ian, answers to G-19 and G-20)
- Status: Accepted
- Context: The calendar event description carried "Contact: <client name>", and with `add_members` it reached members' personal calendars. The link builder filled the campaign from the gig title.
- Decision: No calendar event carries the client's name, fees or notes (BR-38). The option to put events on members' calendars stays. A link's campaign is never filled from the gig (BR-24). Whether the event title (the gig title) may name the client is G-30.
- Alternatives considered: Allow the name in the band calendar only; drop `add_members`.
- Affects IDs: BR-24, BR-38, T-12, T-18, G-19, G-20, G-30
- Reverse if: Not applicable.

## DL-019 — Pipeline stages to be revised
- Date: 3 Dec 2026 (Ian, answer to G-13)
- Status: Accepted; DL-006 is under revision
- Context: DL-006 recorded six stages as built, for confirmation.
- Decision: Ian will give a revised list of stages. Until then the six stages stay. The change is plan step 16, spec first.
- Alternatives considered: Confirm the six stages.
- Affects IDs: D-08, BR-07, BR-11, BR-12, BR-38, BR-45, BR-47, G-13
- Reverse if: Not applicable.

## DL-020 — Defaults confirmed
- Date: 3 Dec 2026 (Ian)
- Status: Accepted
- Context: The first spec-critique recorded behaviour no source stated as gaps with defaults (DL-014).
- Decision: Defaults accepted for G-16, G-18, G-21, G-22, G-24 and G-25. For G-23, a payment's paid date can be any date (plan step A10); the import still never dates a payment in the future.
- Alternatives considered: Not applicable.
- Affects IDs: BR-03, BR-43, BR-46, G-16, G-18, G-21, G-22, G-23, G-24, G-25, T-19
- Reverse if: Not applicable.

## DL-021 — Outcome of the second spec-critique; proposed defaults accepted
- Date: 3 Dec 2026 (Ian: "accept the proposed defaults and fix everything")
- Status: Accepted. Changes how DL-015 applies to the budget
- Context: The second review (`docs/reviews/critique-summary-2026-12-03b.md`) of Business Spec v0.3, Tech Spec v1.2, UI Spec v1.2 and plan revision c found one blocker (the export can hold unsubscribed people) and further code defects, and asked twelve questions with proposed defaults.
- Decision: Defaults accepted: the agent role cannot set a lead's budget; a link needs a contact; the calendar event title is the band, event type and venue, never the gig title (G-30 closed); only the Operator creates agent logins; a suspended login's reset request is answered as for an unknown email and nothing is sent; a tracking open stores only its time and link, kept with the contact; erasure is done by the Operator (G-31); archived contacts are not restored on screen (BR-62); the Users page is computer only; the deposit rules stay as built; cutover waits for self-service reset; A9 comes before the Google keys go into production. Suspension is per band: a person suspended in every band cannot sign in. Spec wording errors fixed (Business Spec v0.4, Tech Spec v1.3, UI Spec v1.3, plan revision d). Code defects become plan steps A11 to A16 and additions to A2, A3, A8, built only after the specs are approved.
- Alternatives considered: Fix the code now (rejected: specs are not approved, and specs change before code).
- Affects IDs: CAP-16, CAP-19, CAP-23, BR-05, BR-15, BR-24, BR-25, BR-26, BR-33, BR-36, BR-38, BR-41, BR-49, BR-57, BR-58, BR-59, BR-60, BR-61, BR-62, G-30, G-31, G-32, T-21 to T-27, UI-OPEN-08 to UI-OPEN-11
- Reverse if: Not applicable.

## DL-022 — Outcome of the third spec-critique; proposed defaults accepted
- Date: 3 Dec 2026 (Ian: "defaults accepted")
- Status: Accepted
- Context: The third review (`docs/reviews/critique-summary-2026-12-03c.md`) of Business Spec v0.4, Tech Spec v1.3, UI Spec v1.3 and plan revision d passed with fixes: no blockers, no new code defects, four majors in the author's wording or design, and ten questions with proposed defaults.
- Decision: Defaults accepted:
  - go live before contact roles (step 4) and per-contact tracking (step 15);
  - the event title is the band and event type, with the venue in the event location only;
  - the agent cannot change consent, archive contacts or gigs, or change templates or saved links until G-26 names them;
  - reset emails come from one system sender set by the Operator, outside any band's daily cap;
  - an admin can suspend and restore an agent;
  - an admin cannot rename people, and adding an email from the other band links that login;
  - Send reset is hidden on a suspended row;
  - a gig Played before it had a contact gets its testimonial to-do when it is next marked Played;
  - read-only members who share a calendar get gigs on it;
  - a Confirmed gig with a reply-by date counts as a reply owed;
  - G-32 closed: an archived contact's opt-out counts for its address everywhere.
  
  Wording fixed in Business Spec v0.5, Tech Spec v1.4, UI Spec v1.4 and plan revision e. Two design gaps are recorded for planned steps: T-28 (database functions for logins and reset) and T-29 (zero deposit).
- Alternatives considered: Not applicable.
- Affects IDs: CAP-21, BR-02, BR-05, BR-15, BR-20, BR-28, BR-33, BR-35, BR-36, BR-38, BR-41, BR-45, BR-57, BR-58, BR-59, BR-61, BR-62, G-10, G-32, T-21, T-28, T-29
- Reverse if: Not applicable.

## DL-023 — Adopt spec v0.3 conventions: read by ID, Files column, build log, tracking
- Date: 2026-12-03
- Status: Accepted (Ian Gotts) on merging this pull request
- Context: On PIapp, spec v0.1 used about 1 billion tokens in two weeks, 98% of them re-reading the specs, a plan grown to 186 KB and the build log on every turn of long sessions. spec v0.3 adds reading by ID, a lean plan, one step per session, model per tier and usage tracking. GW-CRM adopts them before its first build step.
- Decision:
  1. `.spec/` gains `spec_slice.py` (read a step or IDs, not whole specs), `track.py` and `usage_report.py` (usage per step; data in `.spec/usage/`, never committed) and `pre-commit.sh`.
  2. The plan's steps table gains a Files column: the best guess at what each step changes. No step's goal, IDs, dependencies, verification, reversibility or tier changes.
  3. Plan change notes move to `docs/plan-changes.md`; verification results for done steps go in `docs/build-log.md`, and the plan records only "Done <date>".
  4. Config: `plan`, `build_log`, `models` (S haiku, M sonnet, L opus), `verify.precommit` (`npm run typecheck`, which needs no database) and `verify.every` (5: `spec-verify` runs on single steps only for Tier L and HUMAN GATE steps, otherwise on groups of five).
- Alternatives considered: stay on v0.1 conventions until the plan is approved; rejected because moving the change log and adding Files is cheapest before any step is built.
- Affects IDs: none (process only)
- Reverse if: the Files column misleads more than it helps; drop the column. The other parts are harmless to keep.
