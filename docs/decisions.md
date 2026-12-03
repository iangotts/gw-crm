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
