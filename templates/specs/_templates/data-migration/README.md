# Data migration specification profile

Use this profile when existing data must be transformed, backfilled, moved or
reconciled. A schema change with no data movement can use the database profile
alone. This profile documents the migration's observable result and operational
recovery, without assuming a particular tool or deployment process.

## Files to copy

The destination is `docs/specs/[domain]/[feature]/`.

| Source relative to this directory | Destination | Use |
| --- | --- | --- |
| `../core/README.md` | `README.md` | Navigation and review status |
| `../core/spec.md` | `spec.md` | Source/target behavior, preservation requirements and acceptance |
| `../core/plan.md` | `plan.md` | Repository paths, execution ownership and delivery sequence |
| `../core/tasks.md` | `tasks.md` | Bounded preparation, migration and reconciliation work |
| `migration-plan.md` | `migration-plan.md` | Mapping, batching, restart, cutover and recovery details |
| `../core/verification.md` | `verification.md` | Use for a substantial reconciliation/compatibility matrix |

Add the database profile's `data-model.md` or `contracts/database.md` only when
target-schema details or transaction guarantees need their own authoritative
reference. Do not reproduce the same mapping in several documents.

## Content to add

- In `spec.md`, state which records must survive, how invalid/ambiguous records
  are handled, and what consumers must observe during and after the change.
- In `plan.md`, identify real source/target owners, current read/write paths,
  deployment dependencies, compatibility and execution access.
- In `tasks.md`, separate schema preparation, transformation/backfill,
  reconciliation, consumer cutover and cleanup when those phases exist. Mark
  parallel work only when it does not race over the same records or contract.
- In `migration-plan.md`, define the exact mapping, progress/checkpoint key,
  repeat behavior, validation queries and recovery boundary.

## Acceptance examples

- Every eligible source business key maps to the intended target, and missing or
  duplicate keys follow an explicit rule rather than being silently discarded.
- Restarting after a known checkpoint does not duplicate or omit completed work.
- Reconciliation checks counts and semantic values; matching row counts alone
  do not prove correctness.
- Recovery is exercised on a disposable or otherwise approved environment before
  claiming that a destructive migration can be reversed.

Example scope: backfill a new normalized status from an existing legacy field,
retaining unmapped records for an explicit correction path. The specification
must name the mapping and consumer behavior, not merely say “migrate the data.”
Remove example content and unused phases when creating the feature documents.

[Core templates](../core/README.md) · [Database profile](../database/README.md)
