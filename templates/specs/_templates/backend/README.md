# Backend profile

Use this profile for application services, internal operations, APIs, background
jobs, or changes to existing backend behavior. Choose the contracts that describe
the actual interface being changed; an internal calculation does not need an HTTP
contract, and a synchronous operation does not need a job lifecycle document.

## Files to copy

Create the feature folder at `docs/specs/[domain]/[feature]/`. Copy the core files
first, then add applicable companions.

| Source | Destination | When |
| --- | --- | --- |
| [Core README](../core/README.md) | `README.md` | Feature navigation and review status |
| [Core specification](../core/spec.md) | `spec.md` | Required behavior and acceptance scenarios |
| [Core implementation plan](../core/plan.md) | `plan.md` | Repository integration and technical approach |
| [Core tasks](../core/tasks.md) | `tasks.md` | Concrete implementation work |
| [Core verification](../core/verification.md) | `verification.md` | Detailed checks that would overload the core documents |
| [API contract](contracts/api.md) | `contracts/api.md` | Public or internal request/response interface changes |
| [Job contract](contracts/job.md) | `contracts/job.md` | Durable asynchronous execution or scheduled work |

For schema changes, also use the [database profile](../database/README.md). A
backend feature that only reads existing tables does not automatically require a
new data model or migration document.

## Complete spec.md

Describe the caller's goal and observable behavior. Define successful and failed
operations, ownership of the affected data, authorization outcomes, and relevant
edge cases. Distinguish a caller-visible requirement from an implementation choice.

For example, a search feature might require deterministic ordering, an empty
result when nothing matches, and rejection of an invalid filter range. Specify the
actual response contract; do not turn every entity field into a new endpoint.

State compatibility requirements for existing callers and whether the change
introduces a side effect, new failure mode, or asynchronous completion.

## Complete plan.md

Identify the existing routes, handlers, services, repositories, schemas, configuration
and tests involved, using actual repository paths. Define the operation boundary,
transaction owner, validation boundary and dependency calls. Reuse established
authentication, error mapping, logging and dependency injection conventions.

Record only applicable design details:

- Request/response mapping and authoritative contract location.
- Persistence effects, atomicity and concurrency behavior.
- Timeouts, retry ownership and duplicate handling for retriable side effects.
- Failure propagation and cleanup after partial work.
- Compatibility, rollout and rollback implications.
- Configuration or operational evidence needed to diagnose the changed behavior.

Use the job companion when completion survives a request or process. Use the
integration profile when another system owns an important part of the contract.
Link to those documents instead of repeating their schemas here.

## Complete tasks.md

Define bounded work with paths, dependencies, requirement coverage and a completion
check. Establish interface contracts before implementing independent consumers.
Handler/service work and a frontend consumer may proceed in parallel only after
their shared contract is stable and their file ownership does not overlap.

Keep shared model, migration and generated-contract edits coordinated. Do not mark
two tasks parallel when both modify the same handler or generated client.

## Verification focus

Select tests for the changed behavior and its risk. Useful scenarios include valid
requests, empty results, invalid inputs, permission denial, existing-client
compatibility, dependency failure and rollback. Add duplicate/retry/concurrency
scenarios when the operation can be retried or races another write.

Use integration evidence for actual transaction, transport or external-dependency
guarantees. A mock returning a desired value does not prove those guarantees.
Keep all checks planned until commands and outcomes are recorded.

Replace placeholders, remove authoring guidance, and delete unused companion links
before requesting review. See the [shared review checklist](../../standard/review-checklist.md).
