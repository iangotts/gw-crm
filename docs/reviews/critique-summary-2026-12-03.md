# spec-critique summary, 3 Dec 2026

Verdicts: Business Spec, Tech Spec, UI Spec and plan all **PASS WITH FIXES**. No blockers. `trace_check` PASS. Full reports, verbatim:
[business-spec](business-spec-2026-12-03.md), [tech-spec](tech-spec-2026-12-03.md), [ui-spec-and-plan](ui-spec-and-plan-2026-12-03.md).

Nothing below has been fixed yet. Constitution 5.2: each major needs a fix or a logged decision before the specs move to Approved.

## A. Code that breaks a business rule (fix the code; spec stays)
| # | Rule | Problem | Source |
|---|---|---|---|
| A1 | BR-33, BR-34 | The unsubscribe link overwrites a bounced or suppressed status with unsubscribed, and Undo then makes the person subscribed again. A bounced address can get back on the list (`db/migrations/0009_public_forms.sql`, `public_set_subscription`) | Business #3 |
| A2 | BR-40, BR-10 | Gig fee and budget are parsed as JavaScript floats, 0 is accepted, and an archived gig's fee can still be changed (`src/routes/gigs.ts:20`). The payment table also allows 0 in the database (0004) | Business #4, Tech #1, #2 |
| A3 | BR-31 | `EMAIL_PROVIDER=log` works in production: mail is kept in memory and recorded as sent (`src/config.ts:46`) | Tech #10 |
| A4 | BR-20 | Replies owed and payments show "Overdue, <date>", not by how long (`FollowUps.tsx:140`) | UI #2 |
| A5 | BR-43 | Mark paid on Follow-ups records today without asking for the date received | UI #9 |
| A6 | BR-10 | The archived-gig message says "Restore it", but no screen can restore | UI #10 |
| A7 | BR-30, BR-45 | Two sends at once can both pass the daily cap; "once per gig" testimonial depends on matching the to-do's text | Tech #8, #9 |

## B. Behaviour no spec states (Ian decides: add to the spec, or remove from the code)
| # | Behaviour | Source |
|---|---|---|
| B1 | Confirmed gigs can also be put on members' own calendars as invitations (`add_members`), and the event names the client | Tech #4, Q5; UI #7 |
| B2 | The link builder fills the campaign from the gig title and suggests a client surname ("smith-wedding"), against BR-24 | Tech #5 |
| B3 | Read-only members can connect and share their own calendar (BR-03 says they change nothing) | Business #1 |
| B4 | Calendar set-up is hidden on phones | UI #5 |
| B5 | A payment's paid date may be up to 2 days in the future | Business #12 |
| B6 | The import makes a contact from a gig's booking details when none is linked | Tech Q4 |
| B7 | No way to remove a member or disable a login except SQL | Business #5 |
| B8 | What "counts match" means for the final cutover export, whose figures will differ from 5 Nov | Business #2 |
| B9 | Rate limits, calendar lock and token cache assume one server process | Tech #7 |
| B10 | Values not in any source: login limit 10/min per IP, 12-character password, latest 8, testimonial 2 days out, daily cap 200, form 3 s to 2 h, session 14 days | Business Q1, #10, #11; Tech #17 |

## C. Spec wording that misdescribes the code (author errors; fix without a business decision)
Business #6 to #9, #13, #14 · Tech #2 (wording), #3, #6, #11 to #16 · UI #1, #3, #6, #8, #4 (wording) · Plan #1 to #7.

## Resolution, 3 Dec 2026 (DL-014)
- **C** fixed in Business Spec v0.2, Tech Spec v1.1, UI Spec v1.1 and plan revision b.
- **A** added to the plan as steps A1 to A8 (A1 = T-16, A2 = T-11, A3 = T-12, A4 = T-13, A5 = UI-OPEN-04 and UI-OPEN-06, A6 = UI-OPEN-05 and UI-OPEN-07, A7 = T-14, A8 = T-10). Not built: the specs are not yet approved.
- **B** recorded as gaps G-16 to G-25 with defaults (B1 = G-19, B2 = G-20, B3 = G-21, B4 = G-22, B5 = G-23, B6 = G-24, B7 = G-17, B8 = G-18, B9 = G-25, B10 = G-16). Waiting for Ian.
