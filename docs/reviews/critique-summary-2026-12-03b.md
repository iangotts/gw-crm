# spec-critique summary, second run, 3 Dec 2026

Run because the specs changed after the first review (Business Spec v0.3, Tech Spec v1.2, UI Spec v1.2, plan revision c). `trace_check` PASS before the run. Full reports, verbatim:
[business-spec-v0.3](business-spec-v0.3-2026-12-03.md), [tech-spec-v1.2](tech-spec-v1.2-2026-12-03.md), [ui-spec-v1.2-and-plan-c](ui-spec-v1.2-and-plan-c-2026-12-03.md).

| Spec | Verdict | Blockers | Majors | Minors |
|---|---|---|---|---|
| Business Spec v0.3 | PASS WITH FIXES | 0 | 3 | 9 |
| Tech Spec v1.2 | PASS WITH FIXES | 0 | 3 | 3 |
| UI Spec v1.2 | **FAIL** | 1 | 5 | 7 |
| Plan rev c | PASS WITH FIXES | 0 | 6 | 3 |

Nothing below is fixed yet. Every code finding marked "checked" was confirmed against the code by the author after the review.

## A. Code that breaks a rule (new plan steps; spec stays)
| # | Rule | Problem | Source |
|---|---|---|---|
| A11 | BR-36 | **Blocker.** The export screen and `/api/export/subscribers` let a person export unsubscribed, bounced or blocked people (`Subscribers.tsx:109-114`, `subscribers.ts` `s.status = $1`). Checked | UI 1, Plan 6 |
| A12 | BR-33, BR-15 | Archiving a contact who unsubscribed or bounced lets the public form create a new subscribed contact for that address (index and `public_subscribe` skip archived contacts). Checked | Tech 1 |
| A13 | BR-05, BR-32 | `trustProxy: true` lets a caller reset the login and form rate limits by changing `X-Forwarded-For`. Checked | Tech 2 |
| A14 | CAP-04, CAP-20, BR-12 | A gig's contact and venue cannot be set or changed after creation. Checked | UI 4 |
| A15 | CAP-07 | The contact "local" flag is never shown or written, but the export filters on it. Checked | UI 5 |
| A16 | BR-31 | Send disabled with no reason when the provider is `none` | UI 7 |

## B. Ian decides
| # | Question | Proposed default | Source |
|---|---|---|---|
| B1 | Agent and a lead's budget: BR-40 calls the budget money, D-11 says agents never touch money | Agent cannot set the budget | Business 1 |
| B2 | A link built on a gig with no contact | Refused: a link needs a contact | Business 2 |
| B3 | G-30 needs a concrete default for the event title | Title is event type plus venue, never the gig title | Business 3 |
| B4 | Can an admin create an agent login from the Users page? | No: the operator creates agent logins (gated) | Business Q1 |
| B5 | A suspended login asks for a reset | Answered as an unknown email; nothing sent | Business 8 |
| B6 | What a tracking open stores and how long opens are kept | Time only; kept with the contact | Tech Q1 |
| B7 | Erasing a contact's personal data on request | New gap; operator does it in SQL until decided | Tech Q2 |
| B8 | Contact archive has no restore | Keep; admin asks the operator | UI 12 |
| B9 | Users page on phones | Computer only, like calendar set-up | UI Q1 |
| B10 | Deposit rules: needs a fee, no existing payments, 1 to 99 % | Keep as built | Tech 4 |
| B11 | Imported logins have no password at cutover | Step 13 depends on step 7; each person uses self-service reset | Plan 2 |
| B12 | Going live before A9 (client name out of calendar events) | No: A9 before step 9 sets the Google keys | Plan 3 |

## C. Author errors (fix without a business decision)
Business 4 to 7, 9 to 12 · Tech 3, 5, 6 · UI 2, 3, 6, 8 to 11, 13 · Plan 1, 4, 5, 7 to 9.

## Resolution, 3 Dec 2026 (DL-021)
- **B** defaults accepted by Ian, applied in Business Spec v0.4 (BR-25, BR-26, BR-38, BR-41, BR-49, BR-57, BR-58, BR-59; G-30 closed; G-31 opened) and the plan (steps 9 and 13).
- **A** recorded as Tech Spec T-21 to T-27 and UI Spec UI-OPEN-08 to UI-OPEN-11, planned as A11 (export, the blocker), A12 (archived consent), A13 (proxy trust), A14 (gig contact and venue), A15 (local flag), A16 (Send reason), with T-23 in A2, T-26 in A3 and T-27 in A8. Not built: the specs are not yet approved.
- **C** fixed in Business Spec v0.4, Tech Spec v1.3, UI Spec v1.3 and plan revision d. Business Spec Q2 (G-29 in BR-58) and Q4 (what rollback does, G-03) folded in. Not acted on: Business Spec Q3 (whether a Confirmed gig with a reply-by date counts as a reply owed; the built behaviour stands) and plan Q2 (step 5 before 4, 7, 8, 15; manual checks stand until browser tests exist).
