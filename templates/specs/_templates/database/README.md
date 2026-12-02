# Database specification profile

Use this profile for a storage-model change: new tables, constraints, indexes,
reference data, or a change to persistence guarantees. Start with the shared core
and add only the companions needed to make the schema implementable.

## Files to copy

Paths in the first column are relative to this directory. The destination is the
feature folder, such as `docs/specs/[domain]/[feature]/`.

| Source | Destination | Use |
| --- | --- | --- |
| `../core/README.md` | `README.md` | Feature navigation and review status |
| `../core/spec.md` | `spec.md` | Required data behavior and acceptance scenarios |
| `../core/plan.md` | `plan.md` | Repository integration and migration approach |
| `../core/tasks.md` | `tasks.md` | Concrete implementation and verification work |
| `data-model.md` | `data-model.md` | Entity dictionary, relationships, constraints and indexes |
| `contracts/database.md` | `contracts/database.md` | Transaction and integrity behavior when cross-record rules matter |
| `../core/verification.md` | `verification.md` | Detailed matrix for nontrivial migration, integrity or concurrency checks |

This profile README is guidance for authors; it is not copied into the feature.
For a small index change, a concise core plan may be enough. For document or
key/value storage, adapt the entity dictionary and query/consistency sections;
remove relational-key and ER sections that do not describe the actual store.

## Content to add

| Document | Database-specific content |
| --- | --- |
| `spec.md` | Data ownership, uniqueness, required/optional values, permitted state changes, deletion/retention behavior, and observable invalid-write outcomes |
| `plan.md` | Existing model/registry conventions, exact source paths, transaction boundary, deployment compatibility, migration ordering, reference-data ownership and relevant validation commands |
| `tasks.md` | Model/constraint work, migrations, scoped access changes, meaningful database tests, and required operational documentation |
| `data-model.md` | Every persisted field and key, actual FK cardinalities, same-scope relationships, defaults, indexes and their purpose |
| `contracts/database.md` | Save/commit guarantees, writer/read ownership, failure atomicity, lifecycle, locking and retry expectations that the feature actually needs |

Define each field once in `data-model.md`; other documents link to that dictionary.
Use the repository's existing ID, audit, naming and schema conventions rather than
copying a preferred stack into the template. Record migration dependencies from
the current repository graph when implementation begins.

## Acceptance examples

Replace these patterns with feature-specific names and results:

- Given an existing owner, inserting a child for another owner cannot bypass the
  declared ownership constraint.
- A multi-statement valid transaction commits; an invalid final state fails at
  its documented boundary and leaves the previous committed state intact.
- A forward migration preserves existing data and exposes the intended schema.
- A uniqueness or concurrent-write scenario is tested on the actual database
  engine when its behavior is material to the change.

Distinguish schema guarantees from application checks. A metadata assertion or a
lightweight substitute database does not prove engine-specific migrations, locks,
constraints, or permissions. Include only the relevant positive, negative,
concurrency and regression checks; report execution evidence separately from plans.

[Core templates](../core/README.md) · [Template selection](../README.md)
