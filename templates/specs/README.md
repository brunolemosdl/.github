# Technical specifications

Specifications define feature behavior, technical design and implementation work
in the repository. Each feature has a stable domain/name directory and a short
README that links its authoritative documents.

## Documentation guide

| Resource | Purpose |
| --- | --- |
| [Specification guide](standard/README.md) | Document structure, writing conventions, review status and maintenance |
| [Review checklist](standard/review-checklist.md) | Completeness, consistency, contracts and verification |
| [Templates and profiles](_templates/README.md) | Copyable core templates with database, backend, frontend and other profiles |
| [References](standard/references.md) | Primary sources and practices adopted by this repository |

## Domains

| Domain | Scope |
| --- | --- |
| [[domain]]([domain]/README.md) | [what the domain's specifications cover] |

## Feature documents

Use `docs/specs/<domain>/<feature>/` with descriptive, stable names.

| Document | Responsibility |
| --- | --- |
| `README.md` | Short index and the feature's review status |
| `spec.md` | Purpose, behavior, requirements, scenarios and acceptance |
| `plan.md` | Current technical approach, repository integration and validation strategy |
| `tasks.md` | Concrete implementation work, dependencies and justified parallelism |
| Domain companions | Data models, contracts, UI design or operational details where needed |

Detailed verification can live in `verification.md` when it warrants a separate
file. Current design rationale belongs in the plan; a significant architecture
choice may have an ADR. Keep the active specification current and use Git for its
change history.

Start new features with the core and add only the applicable profiles.
