# Integration profile

Use this profile when a feature exchanges data or effects with another application,
external API, event stream, file producer or provider-owned service. It applies to
synchronous and asynchronous interfaces; it does not assume a broker or a new
integration platform.

## Files to copy

| Source | Destination | Purpose |
| --- | --- | --- |
| [Core README](../core/README.md) | `README.md` | Navigation and review status |
| [Core specification](../core/spec.md) | `spec.md` | End-to-end observable behavior |
| [Core plan](../core/plan.md) | `plan.md` | Existing integration points and technical design |
| [Core tasks](../core/tasks.md) | `tasks.md` | Provider/consumer work and dependencies |
| [Integration contract](contracts/integration.md) | `contracts/integration.md` | Authority, schema, delivery and recovery contract |
| [Core verification](../core/verification.md) | `verification.md` | Detailed boundary/failure evidence when needed |

Use the [backend API contract](../backend/contracts/api.md) for a new application-owned
request/response API, or the [job contract](../backend/contracts/job.md) for a durable
worker. Define each wire schema once and reference it from other documents.

## Complete spec.md

Describe the initiating actor, source data, intended destination and observable
success/failure behavior. Identify the authoritative system for each business fact
and the expected behavior when systems disagree or are temporarily unavailable.

State the required freshness, completeness and compatibility outcomes. Include
relevant empty/duplicate/out-of-order/partial-input scenarios without assuming all
integrations need the same delivery guarantees.

## Complete plan.md

Use actual connector, client, handler, configuration and test paths. Identify
the provider's versioned contract and which repository owns mappings, validation,
retry decisions and observability. Document transaction boundaries around local
writes and external effects.

Capture applicable timeouts, retry budgets, ordering, rate limits, checkpoints,
duplicate handling and recovery from uncertain outcomes in the integration contract.
Reuse the project's authentication and secret-management mechanisms. Identify
environment prerequisites without putting credentials in the spec.

## Complete tasks.md

Establish the authoritative contract and provider/consumer responsibilities first.
Provider and consumer implementations may proceed in parallel after their shared
schemas, error semantics and test fixtures are agreed and file ownership is separate.

List cross-repository dependencies explicitly. A contract stub can unblock isolated
development, but does not count as proof that the real systems integrate. Reserve
an integration task for the actual boundary and failure cases.

## Verification focus

Choose evidence for the guarantees this feature promises: mapping validation,
schema compatibility, empty/invalid records, replay, interrupted processing,
provider timeout, credential failure, partial effects and reconciliation.

For example, a file importer may need a deterministic replay result after a crash
halfway through a file; a read-only provider query may only need timeout, response
validation and empty-result handling. The specification should state the chosen
outcomes rather than copy a universal retry checklist.

Remove unused sections, replace placeholders and verify authoritative external
references before review. See the [shared review checklist](../../standard/review-checklist.md).
