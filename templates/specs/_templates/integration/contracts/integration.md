# [Integration name] contract

<!-- Fill only the relevant transport and delivery concerns. Keep one authoritative
schema and link its actual version; do not duplicate an entire API/event schema
that is maintained in another repository. Remove guidance before review. -->

## Boundary and authority

| Concern | Definition |
| --- | --- |
| Requirements | [Requirement IDs] |
| Producer/provider | [System and owning module/team] |
| Consumer | [System and owning module/team] |
| Initiation | [Request, event, file, schedule or operator action] |
| Authoritative facts | [Which system owns each business identity/value] |
| Contract location/version | [Repository path or versioned provider reference] |
| Compatibility owner | [Who coordinates provider/consumer changes] |

[Define the operation, its success boundary and the data/effects crossing it.]

## Transport and schema

| Property | Contract |
| --- | --- |
| Interface | [Endpoint/topic/file format or other actual boundary] |
| Schema/version | [Authoritative schema identifier and compatibility rule] |
| Authentication/access | [Existing mechanism and required access] |
| Size/rate limits | [Actual limits relevant to the requirement] |
| Timeout/deadline | [Owner and configured limit, when relevant] |

| Source field | Target field | Type/format | Transformation | Invalid/missing behavior |
| --- | --- | --- | --- | --- |
| [source] | [target] | [type/unit/time zone] | [explicit mapping or none] | [reject/default/preserve with reason] |

[Define identifiers, timestamp/time-zone semantics, precision, null/empty handling,
enum mapping and any schema evolution rules. Do not silently change source identity
or infer missing business meaning from a display label.]

### Representative exchange

```json
{
  "[field_name]": "[representative_value]"
}
```

<!-- Replace with the actual format/types or reference a checked-in fixture. -->

## Delivery, duplicates and ordering

[Describe the guarantee actually provided by the transport and the additional
behavior required by the consumer. State how duplicates are identified, the scope
of that identity, and whether order matters. For unordered data, define conflict
or stale-update handling only if the feature requires it.]

[For retryable effects, define the request/event/file-record identity, persistence
boundary, concurrent duplicate behavior and replay result. If no deduplication is
needed, explain why the operation's semantics make a duplicate harmless.]

## Failure and recovery

| Boundary case | Local durable state | External effect/acknowledgement | Recovery |
| --- | --- | --- | --- |
| [validation failure] | [state] | [result] | [correct/reject/continue rule] |
| [timeout or unavailable provider] | [state] | [known or uncertain outcome] | [retry owner/budget or reconciliation] |
| [crash after effect but before acknowledgement] | [state] | [effect may exist] | [how to determine and complete safely] |
| [partial batch/file, if applicable] | [committed subset/checkpoint] | [acknowledged subset] | [resume/replay/rollback rule] |

[Define atomicity boundaries, which failures are retryable, who retries and when
processing stops. Do not imply a transaction spans a remote system unless the
actual platform provides that guarantee.]

## Operations and compatibility

[Define environment configuration and secret references, required provider/test
access, correlation identifiers and diagnostics needed for recovery. Record
retention/access constraints that actually apply.]

[Describe rollout order and compatibility when producer and consumer deploy
independently. Name the owner of a schema change; link the single authoritative
contract instead of maintaining parallel copies.]

## Verification

| Scenario | Observable result | Environment/fixture | Check |
| --- | --- | --- | --- |
| [valid exchange] | [correct durable mapping/effect] | [representative fixture] | [test ID] |
| [invalid/empty/unknown-version input] | [defined outcome] | [fixture] | [check] |
| [duplicate, interrupted or partial exchange] | [defined recovery guarantee] | [fault injection or real boundary] | [check] |
| [provider/consumer compatibility] | [supported versions still interoperate] | [contract/integration environment] | [check] |

These are planned checks. Record actual commands, environments, results and
unavailable provider checks in the feature's verification evidence.
