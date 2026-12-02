# [Interface name] API contract

<!-- Authoring guidance: use for an actual request/response interface. Replace
placeholders and remove unused HTTP-specific sections for an internal/RPC interface.
If OpenAPI, protobuf or another checked-in schema is authoritative, link it and
document behavior here rather than maintaining a second conflicting schema. -->

## Ownership and purpose

| Concern | Definition |
| --- | --- |
| Contract owner | [Owning module/team] |
| Callers | [Applications or modules using the interface] |
| Requirements | [Requirement IDs from spec.md] |
| Authoritative schema | [Repository path or versioned external reference] |
| Compatibility target | [Existing callers or supported versions] |

[Describe the business operation and its observable outcome.]

## Operation

| Property | Contract |
| --- | --- |
| Operation name | [Stable operation identifier] |
| Transport | [HTTP method/path, RPC method or internal interface] |
| Authentication | [Existing authentication mechanism or explicit public access] |
| Authorization | [Required access checks and resource ownership boundary] |
| Side effects | [State changes or explicit read-only behavior] |
| Completion | [Synchronous result or reference to an asynchronous job contract] |

## Request

| Field | Location | Type | Required/default | Validation and meaning |
| --- | --- | --- | --- | --- |
| [name] | [path/query/header/body] | [type] | [required/default] | [limits, format, ownership and semantics] |

[Define absent versus null versus empty behavior, unknown-field handling and any
cross-field rules. Use the repository's normal validation conventions.]

### Valid example

```json
{
  "[field_name]": "[valid_value]"
}
```

<!-- Replace the example with the real wire shape and data types; do not preserve
string placeholders for fields that are numbers, booleans, arrays or objects. -->

## Response

| Field | Type | Presence | Meaning |
| --- | --- | --- | --- |
| [name] | [type] | [always/conditional] | [caller-visible semantics] |

[Define success status/result, empty result, identifiers and any response metadata.
State whether response values describe the completed operation or a pending one.]

### Success example

```json
{
  "[field_name]": "[response_value]"
}
```

## Errors

| Condition | Error code/result | Transport mapping | Caller behavior | Verification |
| --- | --- | --- | --- | --- |
| [invalid input] | [existing or defined code] | [status/RPC result] | [correct input; do not retry unchanged] | [test ID] |
| [missing or inaccessible resource] | [code] | [mapping consistent with access policy] | [expected recovery] | [test ID] |
| [dependency or concurrency failure, if applicable] | [code] | [mapping] | [retry or reconcile rule] | [test ID] |

[Define failure atomicity and whether a caller can observe partial effects.
Reference the existing error envelope; avoid exposing internal errors or secrets.]

## Collection behavior

<!-- Keep only for collection operations. -->

[Define filter semantics, deterministic ordering and tie-breaker, pagination
model/default/maximum, continuation behavior and result consistency during writes.]

## Retried mutations

<!-- Keep only where retries or duplicate requests can create side effects. -->

[Define whether the operation is naturally idempotent or needs an existing
request key. State key scope/lifetime, concurrent duplicates, changed payload under
the same key, replayed response and recovery from an uncertain prior outcome.
Do not introduce a new idempotency subsystem when the operation does not need one.]

## Compatibility and verification

[Describe additive/breaking changes, rollout across callers and server, and any
deprecation window required by the actual project.]

| Scenario | Expected result | Check |
| --- | --- | --- |
| [valid caller and request] | [observable result] | [test ID/command] |
| [invalid input or denied access] | [specific contract failure, no forbidden side effect] | [check] |
| [existing caller or retry boundary] | [compatibility or duplicate-handling result] | [check] |

Checks are planned until their execution results are recorded in the feature's
verification evidence.
