# Specification templates

Start with the [core templates](core/README.md) for every feature. Add a domain
profile only when its design concerns apply. A feature spanning several domains
uses one shared core and combines the relevant profiles.

Read the [specification guide](../standard/README.md) for writing, review, and
maintenance conventions.

## Select a profile

| Profile | Typical use |
| --- | --- |
| [Core only](core/README.md) | A bounded change whose requirements and technical plan fit the common documents |
| [Database](database/README.md) | Tables, relationships, constraints, indexes, schema migrations, and database integrity |
| [Backend](backend/README.md) | Service behavior, application boundaries, APIs, background work, and internal operations |
| [Frontend](frontend/README.md) | Pages, components, user interactions, accessibility, and browser/client state |
| [Integration](integration/README.md) | Provider/consumer contracts, external systems, files, events, and synchronization boundaries |
| [Full stack](full-stack/README.md) | One user-facing feature requiring coordinated frontend and backend changes |
| [Data migration](data-migration/README.md) | Transforming existing data, mapping, reconciliation, restartability, and rollback/recovery |
| [Infrastructure](infrastructure/README.md) | Deployment, runtime configuration, resources, networking, and operational changes |
| [Bug fix](bugfix/README.md) | Reproducing an observed failure, bounding the correction, and proving regression coverage |

Use the optional [ADR template](adr.md) for a significant architecture choice that
needs its own durable context and consequences. It is not required for every feature.

## Create a feature

The example below creates a new feature directory. Replace the example domain/name
with the intended feature and check that existing files will not be overwritten.
Run from the repository root:

```bash
spec_target='docs/specs/example/feature-name'
mkdir -p "$spec_target"
cp docs/specs/_templates/core/README.md "$spec_target/README.md"
cp docs/specs/_templates/core/spec.md "$spec_target/spec.md"
cp docs/specs/_templates/core/plan.md "$spec_target/plan.md"
cp docs/specs/_templates/core/tasks.md "$spec_target/tasks.md"
```

Then follow the selected profile README for its companion files and additions.
Copy `core/verification.md` only when detailed verification needs a separate file.
Add links to copied companions in the feature README. Do not link to a document that
has not been created.

Square-bracket text such as `[feature name]` marks a placeholder. Replace it
with feature-specific content, remove unused sections and
authoring notes, and reconcile requirements, design, tasks, and verification before
review. Keep unresolved behavior visible rather than inventing a default that
changes the feature. Add the new feature to its domain index.

## Combining profiles

| Change | Composition |
| --- | --- |
| New service endpoint backed by new tables | Core + Backend + Database |
| New screen using an existing API | Core + Frontend; reference the existing authoritative API contract |
| New end-to-end workflow with a new API | Core + Full stack; add Backend, Frontend, or Database companions only where they add detail |
| External system import | Core + Integration; add Data migration if existing data must be transformed |
| Schema correction for an existing bug | Core + Bug fix + Database as applicable |

Profiles describe concerns to cover, not extra implementation scope. Adding the
Database profile does not imply a new database, and adding Integration does not
imply a new broker, synchronization framework, or contract registry.
