# spec-critique (second run): Business Spec v0.3, 3 Dec 2026

Reviewer: fresh-context read-only reviewer (spec-reviewer instructions, run as a general-purpose agent). Brief: constitution, spec, decision log, code; lens for Business Spec. Report verbatim below.

---

## Verdict: PASS WITH FIXES

## Findings
| # | Severity | Location | Breaks | Evidence | Fix |
|---|---|---|---|---|---|
| 1 | major | BR-59 vs D-11 and BR-40 | Rules contradict each other (constitution 4.3: contradicting authority statements). D-11 says the agent role can "never ... touch money". BR-40 defines a lead's budget as a money amount. BR-59 lets the agent "create and update ... gigs" and refuses only payments, fee quoted and fee note, so the agent can set or change the budget. | BR-40: "A money amount is a gig's fee quoted, a lead's budget or a payment" | Ian decides. Either add "a lead's budget" to BR-59's refused list (and its testable statement), or narrow D-11 to say which money is meant. Log a DL entry either way. |
| 2 | major | BR-24 / D-09 vs BR-25 / CAP-11 | Gap with no default; a rule that cannot be implemented as written. A link must map to exactly one contact, but a link can also be built "for a gig", and a gig can have no contact. The code allows a link with no contact (`src/routes/links.ts:144` falls back to the gig's `contact_id`, which can be null). BR-26 then has no contact to record the open against. | D-09: "Every tracking link is unique to one contact" | Add a rule for a link built on a gig that has no contact (refused, or anonymous with no open recorded). Open a gap with a default if Ian has not decided. |
| 3 | major | BR-38 vs G-30 | Untestable rule; gap with no usable default. BR-38's test ("no event text names the client") cannot pass while the event title is the gig title. G-30's default depends on "when the gig title may name the client" and ends "Ian to choose", so it cannot be decided or built. | G-30: "when the gig title may name the client; Ian to choose" | Give G-30 a concrete default, e.g. "the event title is always event type plus venue, never the gig title". Make BR-38's testable statement cover the title. |
| 4 | minor | BR-20 | Undefined term. "Finished" is defined only for to-dos (section 4 terms), but BR-20 applies it to gigs too. The code leaves out Played and Lost gigs (`src/routes/activity.ts:129`, `stage NOT IN ('played','lost')`). | "Finished and archived items are left out" | Change it to "finished to-dos, closed gigs and archived gigs are left out". |
| 5 | minor | BR-11 | Untestable. "Latest 8" does not say what it is ordered by: gig date, stage-change time or creation time. | "Played and Lost show the latest 8" | Name the sort key and add a testable statement for it. |
| 6 | minor | BR-45 | Undefined term. "Two days out" does not say two days from what. The code uses the time the stage is changed (`src/routes/gigs.ts:245`, `now() + interval '2 days'`), not the gig date. | "adds one to-do, two days out" | Change it to "due two days after the gig is marked Played". |
| 7 | minor | CAP-19, CAP-23 vs section 1 Operator | Wrong actor. Section 1 says the Operator runs the import, migrations and deploys outside the app. CAP-19 and CAP-23 give the actor as Admin. | Section 1: "Operator ... Runs `create-user`, the import, migrations and deploys" | Change the actor on CAP-19 and CAP-23 to Operator, keeping Admin only for go or no-go and cutover sign-off. |
| 8 | minor | BR-05 vs BR-58 / BR-57 | Undefined or duplicate term, and a gap with no default. BR-05 says "disabled user" and BR-58 says "suspended login". Neither rule says whether a suspended login can request or receive a password reset. | BR-05: "a wrong password, an unknown email and a disabled user" | Use one term and define it in the section 4 terms. State what happens to a reset request from a suspended login (default: answered as for an unknown email, nothing sent). |
| 9 | minor | G-16 (closed) | Missing rule. G-16 confirms "sessions last 14 days from last use", but no BR states it, so no testable statement or trace covers it. | G-16: "sessions last 14 days from last use" | Add a BR with the 14-day sliding session and a testable statement, mapped to CAP-01. |
| 10 | minor | BR-32 | Untestable. "Rate limits" has no value, so no test can check it. | "a fill time of at least 3 seconds and at most 2 hours ..., and rate limits" | State the built limits (count, window and key), marked [as built, confirm]. |
| 11 | minor | BR-41 | Untestable. The rounding rule is not stated, and the testable statement passes for any rounding because the balance is the remainder. | "rounds the deposit once and makes the balance the remainder" | State the rounding (to the cent, and which way), and add a case that checks the deposit value itself. |
| 12 | minor | CAP-16 / BR-38 vs G-19, DL-018 | Missing actor and rule. Putting confirmed gigs on members' own calendars as invitations is kept (DL-018), but no CAP or BR says who may turn it on or when it applies. It appears only in a closed gap and in BR-38's "a member's own" calendar. | DL-018: "The option to put events on members' calendars stays" | Add it to CAP-16 (actor: admin) and add a BR with a testable statement. |

## Questions for the author
- BR-58 lets an admin add a login "with a role". Can an admin create an agent login (agent role) from the Users page, or does only the Operator do that? DL-009 says an agent is "never admin". CAP-21 says the agent is "approved by admin", but no rule says how that approval works.
- G-29's default ("Neither is allowed": no self-suspension, the last admin cannot be removed) is not in BR-58. Should BR-58's testable statement include it while G-29 is open, as G-27's default is referenced from BR-57?
- BR-12 warns when "a reply is owed or overdue" on any gig card. Should a Confirmed gig with a reply-by date show in replies owed? The code includes it (only Played and Lost are left out), and "owed" is not defined beyond BR-20.
- BR-56: "the rollback window" relies on G-03's 30-day default. Is rollback after D-12's big-bang switch meant to include re-entering into GW-GIG the data created in GW-CRM? No rule says what rollback does.

## Checked and clean
- D-01 to D-13 against DL-001 to DL-020: reasons, alternatives and reverse conditions match. D-09 and BR-24/BR-26 reflect DL-017 superseding DL-007. D-11 and BR-52/BR-53/BR-59 reflect DL-015, except finding 1. D-08 and G-13 reflect DL-019.
- BR-43 matches DL-020 (any paid date, and the import never dates a payment in the future, BR-48).
- The v0.3 change log names the IDs touched. Every open gap (G-01 to G-03, G-05 to G-10, G-13, G-15, G-26 to G-30) has an owner and a default, except the unusable default in G-30 (finding 3).
- No contradictions among BR-01 to BR-04, BR-21, BR-27 and BR-53 (send only by a person). BR-03 says read-only members may share their own calendar, and nothing contradicts it.
- BR-07, BR-09, BR-38 and BR-47 agree on postponed and lost handling. BR-12 and BR-11 agree on what "open" and "upcoming" mean.
- Import rules BR-46 to BR-51 match DL-002, and BR-46's figures are tied to the 5 Nov export.
- Constitution 8.6 to 8.8 rules are reflected in BR-21, BR-40, BR-37 and BR-38.
- Appendix B covers CAP-01 to CAP-23.
