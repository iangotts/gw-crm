# spec-critique summary, third run, 3 Dec 2026

Run after the second round's fixes (Business Spec v0.4, Tech Spec v1.3, UI Spec v1.3, plan revision d). `trace_check` PASS. Full reports, verbatim:
[business-spec-v0.4](business-spec-v0.4-2026-12-03.md), [tech-spec-v1.3](tech-spec-v1.3-2026-12-03.md), [ui-spec-v1.3-and-plan-d](ui-spec-v1.3-and-plan-d-2026-12-03.md).

| Spec | Verdict | Blockers | Majors | Minors | Previous findings resolved |
|---|---|---|---|---|---|
| Business Spec v0.4 | PASS WITH FIXES | 0 | 2 | 6 | 12 of 12 (finding 4 reworded wrongly: new major 1) |
| Tech Spec v1.3 | PASS WITH FIXES | 0 | 1 | 5 | 5 of 6 (agent attribution partial) |
| UI Spec v1.3 | PASS WITH FIXES | 0 | 1 | 4 | 13 of 13 |
| Plan rev d | PASS WITH FIXES | 0 | 0 | 5 | 9 of 9 |

No new code defects were found. Every finding is spec or plan wording, or a design detail for a planned step.

## Majors
| # | Where | Problem | Proposed fix |
|---|---|---|---|
| M1 | Business BR-20 | Author regression in v0.4: "closed gigs are left out" hides Played gigs that owe money (BR-44) and testimonial to-dos (BR-45) | Exclusion applies to replies owed and to follow up only; to-dos listed until finished; payments follow BR-44 |
| M2 | Business BR-62, BR-15, G-32 | "An archived contact's consent still counts" has no scope: hand-set consent, export and send check only the new contact | Make the default of G-32: a suppressed, bounced or unsubscribed status on any contact with that email, archived included, counts for the form, hand-set consent, export and send; widen T-21 and A12 |
| M3 | Tech §4, §5 | Users and reset routes need to create logins and set other people's passwords, which `crm_app` cannot do and constitution 8.2 does not allow through `withSystem` | Narrow SECURITY DEFINER functions (create login, find reset, set password), named in §4 and a new T- entry for step 7 |
| M4 | UI S-01 | A suspended login gets its own message at sign-in, against BR-05 | Standard failed-login answer at sign-in; the suspended message only on an open session's next request |

## Decisions for Ian (with proposed defaults)
| # | Question | Proposed default |
|---|---|---|
| D1 | Go live before step 4 (contact roles) and step 15 (per-contact tracking)? | Yes: both follow after cutover; logged as a decision |
| D2 | A venue can name the client ("Smith residence"); should it stay in the event title? | Title is band and event type only; venue goes in the event location, as today |
| D3 | Can the agent change consent by hand, archive contacts or gigs, or edit templates? | No to all three until G-26 names them |
| D4 | Sender of password reset emails | One system sender set by the Operator (`SYSTEM_FROM_EMAIL`), not counted against a band's daily cap |
| D5 | Can an admin suspend or restore an agent login? | Yes, suspend and restore only |
| D6 | Can one band's admin rename a person who is also in the other band? Adding an email that has a login in the other band? | Name changes only by the person or the Operator; adding links the existing login with a new membership |
| D7 | Reset for someone suspended in this band but active in another | Admin's Send reset hidden on a suspended row; the person can still use the self-service page |
| D8 | Gig first Played with no contact, then a contact added and Played again | One testimonial to-do is added then |
| D9 | Do read-only members who share a calendar get gigs on it (BR-61)? | Yes, as built |
| D10 | Confirmed gig with a reply-by date counts as a reply owed? | Yes, as built |

## Minors (author errors, fix without a decision)
Business 3 to 8 · Tech 2 to 6 · UI 2 to 5 · Plan 1 to 4.

## Resolution, 3 Dec 2026 (DL-022)
- **Majors** fixed: M1 in BR-20; M2 in the "opted out" term, BR-15, BR-28, BR-33, BR-35, BR-36, BR-62, T-21 and A12; M3 in Tech Spec section 4 and T-28; M4 in UI Spec Login and the BR-58 row.
- **Decisions** D1 to D10 accepted and applied (Business Spec v0.5, Tech Spec v1.4, UI Spec v1.4, plan revision e).
- **Minors** fixed, including Business 3 (BR-41, T-29) and Tech 6 (reset rate limits, sender, sessions ended).
