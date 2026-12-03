# Constitution — GW-CRM

Adopted 3 Dec 2026, after phases 1 to 9 were built. Sections 1 to 7 are the spec harness defaults; section 8 is this project's.

Rules every agent and every human obeys on this project. Short on purpose. If a rule is not checkable, it does not belong here.

## 1. Authority
1. The Business Spec is the authority. Tech and UI specs implement it; they never override it.
2. Precedence when documents disagree: Business Spec > decision log > Tech Spec > UI Spec > code.
3. A conflict is never resolved silently. Record it in the decision log, then fix the lower document.

## 2. Identifiers
1. Every requirement has a stable ID (BR-, CAP-, D-, G-). IDs are never reused or renumbered.
2. Tech and UI specs must cover every authority ID (implemented, or explicitly "deferred: <reason>").
3. `.spec/trace_check.py` must pass before any spec is called final and before any build starts.

## 3. Change control
1. Spec changes come before code changes. No code that implements something the spec does not say.
2. Every spec change bumps the version and adds a changelog line naming the IDs touched.
3. Every decision with a trade-off gets a decision-log entry (what, why, alternatives, what would reverse it).

## 4. Human gates (agent stops and asks)
1. Before spec status moves from Draft to Approved.
2. Before any change that is hard to undo: data migration, deleting data, spending money, publishing, changing credentials.
3. When two authority statements contradict each other.
4. When an assumption would change scope, cost, or a user-visible behaviour.

## 5. Review
1. Reviews run in a fresh context by `spec-reviewer` (read-only). The author never grades their own work.
2. A blocker finding stops the pipeline. Major findings need a fix or a logged decision to accept.

## 6. Build
1. Plan before build; small, reversible steps; each step names the IDs it satisfies.
2. Each step has a verification (test, command, or a written manual check) defined before the step is built.
3. Never mark a step done on the agent's say-so; show the verification result.

## 7. Drift
1. Code, specs and decisions are re-compared at every milestone with `spec-drift`.
2. Drift is fixed in the direction the decision log says, not whichever is easier.

## 8. Project-specific rules
Each rule names how it is checked.

1. **Band data stays apart in the database.** Every new tenant table has `tenant_id`, a forced row-level security policy and composite `(tenant_id, id)` foreign keys. Check: `npm run db:test` and the "another band" cases in `npm test` pass; review of every new migration.
2. **Tenant data is reached only through `withTenant`.** `withSystem` (owner connection, no row-level security) is used only in `src/sessions.ts`, `src/cli/`, `src/import/load.ts` and, for a person's encrypted Google token only, `src/calendar.ts`. Check: `grep -rln withSystem src/ --include=*.ts` lists only those and `src/db.ts`.
3. **The tenant comes from the session, never from the request.** Check: `test/api.test.ts` "ignores a tenant_id sent in the body".
4. **Personal data never enters git.** GW-GIG exports, import reports and any CSV of contacts stay out of the repo. Check: `.gitignore` keeps `exports/`, `*.csv`, `import-report/`; `git ls-files '*.csv'` is empty.
5. **Secrets live only in environment variables.** No key, password or token is committed or written in a spec. `FORM_SECRET` is never changed in production once unsubscribe links have gone out. Check: review; `.env` is ignored.
6. **Nothing is sent without a person.** No code sends an email, text or message on a timer or trigger; every send starts from a person pressing Send (BR-21, BR-27). An agent login must not be able to send until G-04 is resolved (BR-53). Check: `src/server.ts` starts no sender; review of any new background job.
7. **Money is exact.** Amounts are stored and summed as decimal in the database, never as floating point in the server or browser (BR-40). Check: `test/money.test.ts`.
8. **Calendar events carry no money or notes**, and a band sees only busy times from a person's calendar (BR-37, BR-38). Check: `test/calendar.test.ts`.
9. **Migrations are append-only.** An applied migration is never edited; a change is a new numbered file. Check: `git log` on `db/migrations/` shows only additions.
10. **Human gates for this project** (in addition to section 4): applying a migration to production; running `npm run import -- --yes` against any database that is not a scratch copy; creating, disabling or changing the role of a login; creating or rotating `FORM_SECRET`, `CALENDAR_KEY`, SendGrid or Google keys; deploying to Railway; anything on cutover day (BR-55).
11. **Tests stay green.** Every command in `.spec/config.json` `verify.commands` passes before a step is marked done.
12. **GW-GIG is not changed from this repo.** GW-CRM has no code that writes to GW-GIG (D-01).
