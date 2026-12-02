# Full-stack specification profile

Use this profile when one user outcome requires coordinated frontend and backend
changes, with database or integration work where needed. Maintain one feature
specification and one authoritative definition of each shared contract.

## Compose the feature

Create `docs/specs/[domain]/[feature]/`. Copy the shared core once, then add only
the applicable companion documents.

| Source | Destination | When to include |
| --- | --- | --- |
| [Core README](../core/README.md) | `README.md` | Feature navigation and one review status |
| [Core specification](../core/spec.md) | `spec.md` | End-to-end outcomes, scope, scenarios, and acceptance criteria |
| [Core plan](../core/plan.md) | `plan.md` | Layer boundaries, repository paths, dependencies, rollout, and validation |
| [Core tasks](../core/tasks.md) | `tasks.md` | Coordinated implementation work and integration points |
| [API contract](../backend/contracts/api.md) | `contracts/api.md` | A new or changed frontend/backend interface |
| [UI design](../frontend/ui-design.md) | `ui-design.md` | A screen or flow with material UI behavior |
| [Database model](../database/data-model.md) | `data-model.md` | Persistent data changes |
| [Database contract](../database/contracts/database.md) | `contracts/database.md` | Material transaction/integrity/lifecycle behavior |
| [Integration contract](../integration/contracts/integration.md) | `contracts/integration.md` | An external or asynchronous integration boundary |
| [Core verification](../core/verification.md) | `verification.md` | A detailed cross-layer acceptance matrix |

Use the [backend](../backend/README.md), [frontend](../frontend/README.md), and
[database](../database/README.md) profiles for domain detail. A full-stack feature
does not imply a database migration, a new endpoint, or an external integration.
Do not copy companion files that have no role in the change. Remove unused
placeholder sections and template guidance before review.

## Document responsibilities

`spec.md` describes the user-visible outcome and failure/recovery behavior across
the whole flow. `plan.md` identifies which layer owns each responsibility and how
the implementation fits the actual repositories. The API contract owns request,
response, validation/error, authorization, and compatibility details. The UI
document references that contract and specifies presentation and interaction;
it does not redefine the same payload or invent additional server behavior.

| Responsibility | Owner and repository/path | Authoritative contract | Consumers |
| --- | --- | --- | --- |
| [capability or interface] | [team/module/path] | [contract path and version] | [consuming layers] |

If the work spans repositories, record the owning repository/path and a contract
version or commit that consumers can reference. Link to the owner rather than
maintaining copies of the same API schema or database rules in every repository.
Identify the change order when old and new deployed components must coexist.

## Implementation and parallel work

Define shared contracts and their representative examples before work that depends
on them. Frontend and backend implementation may then proceed in parallel with
contract-derived fixtures or mocks, provided their source paths are independent.
Database work can proceed in parallel only after its ownership, schema and migration
dependencies are clear; a backend change that requires the migration must declare
that dependency.

In `tasks.md`, identify the shared-contract work, independent implementation work,
and final integration work. Mark `[P]` only when files do not overlap and required
contracts are already defined. Editing the same generated client, route registry,
shared model, or migration revision requires coordination rather than an automatic
parallel label.

## Acceptance and rollout

Cover one complete user journey and the failure boundaries introduced by the
change. For example, a rejected save should produce the documented API error,
retain the intended UI state, and leave persistent data unchanged where atomicity
is required. Validate the authoritative contract and any cross-layer mapping;
isolated green component tests do not alone prove an end-to-end integration.

Describe applicable deployment ordering, backward-compatible transitions, and
rollback or recovery limits. Use feature flags only when the design requires them.
Record the checks actually executed separately from the planned test matrix.

[Specification standard](../../standard/README.md) · [All template profiles](../README.md)
