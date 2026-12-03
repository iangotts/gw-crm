# Baseline verification, 3 Dec 2026

Commands from `.spec/config.json` `verify.commands`, run on branch `spec-adoption` (code identical to `phase-1-schema` at `0fe17e5`) against a fresh scratch Postgres 16 database (migrated and seeded).

| Command | Result |
|---|---|
| `npm run typecheck` | Pass |
| `npm test` | 13 files, 186 tests, all pass |
| `npm run db:test` | "all isolation tests passed" |
| `npm --prefix web run typecheck` | Pass |
| `npm --prefix web test` | 6 files, 41 tests, all pass |

This is only the command run. It is not the per-ID `spec-verify` verdict table, which is plan step 1.
