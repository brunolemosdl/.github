# Data migration plan: [Feature name]

<!-- Complete this document with the actual migration and remove instructional
comments and phases that do not apply. Examples and proposed checks are not
execution evidence. Never include production credentials or private payloads. -->

## Outcome and boundaries

[State the exact source-to-target change, preservation requirements and consumer
cutover condition. Reference spec.md for behavior and data-model.md when used for
target fields. Identify what this migration does not own.]

| Concern | Contract |
| --- | --- |
| Source and authority | [Store, entity/version and owning team/module] |
| Target and authority | [Store, entity/version and owning team/module] |
| Eligible records | [Deterministic filter and business key] |
| Expected scale | [Measured count/size or explicitly unknown] |
| Execution owner | [Existing job/operator/service and source path] |
| Concurrent changes | [Write policy while migration runs] |

## Mapping

| Source field / condition | Target field / action | Transformation | Absence / invalid input | Collision rule |
| --- | --- | --- | --- | --- |
| `[source]` | `[target]` | [Exact conversion/normalization] | [Keep/reject/quarantine/default with reason] | [Stable-key behavior] |

[Define precision, units, timezone, case sensitivity, enumeration mapping,
identifier preservation and ordering only where those facts matter. A checksum
or generated row ID is not automatically the business deduplication key.]

## Preconditions and compatibility

| Precondition | Verification | Failure action |
| --- | --- | --- |
| [Required target schema/access/source condition] | [Command or query] | [Stop/correct/other] |

[Describe how existing and updated consumers coexist. Use expand/backfill/cutover/
contract phases only when compatibility requires them. Identify any constraints
that are validated after backfill and the exact condition for enabling them.]

## Execution and restart

| Phase | Work | Transaction / batch boundary | Checkpoint | Completion condition |
| --- | --- | --- | --- | --- |
| [Phase] | [Bounded transformation] | [Commit unit and expected resource limit] | [Deterministic progress key] | [Verifiable result] |

[State ordering, locking, timeout/retry behavior and rate/resource limits when
relevant. Specify repeated-run behavior for already completed records and records
changed after the initial read. Checkpoints must describe durable committed work;
logging an attempted batch is not a committed checkpoint.]

## Validation and reconciliation

| Check | Source expectation | Target expectation | Tolerance / pass condition | Evidence |
| --- | --- | --- | --- | --- |
| [Count/key/value invariant] | [Query/result shape] | [Query/result shape] | [Exact or justified tolerance] | [Planned command/report location] |

[Include missing keys, duplicate keys, semantic field comparisons, representative
edge cases and application-level consumption where relevant. Distinguish migrated,
rejected, intentionally excluded and pending records so totals reconcile.]

## Dry run and rollout

[Name the environment, representative data, read/write behavior and output of a
dry run. Define who runs the real migration through the existing deployment
process, what progress signals are observed, and the condition for pausing or
continuing. Do not label an unexecuted rehearsal as successful.]

## Recovery and cleanup

| Failure point | Preserved recovery material | Recovery action | Data-loss / compatibility boundary | Verification |
| --- | --- | --- | --- | --- |
| [Point] | [Backup/checkpoint/original fields/reference] | [Testable procedure] | [Known limitation] | [How restoration is checked] |

[State whether rollback is a reverse transform, restore, forward correction or
consumer reversion. If a phase is irreversible, identify that boundary and the
required recovery evidence. A schema downgrade does not prove data restoration.
List when temporary columns, jobs or files can be removed without breaking
consumers.]

## Execution record

| Environment / revision | Command or job | Outcome | Reconciliation evidence | Remaining issue |
| --- | --- | --- | --- | --- |
| [Populate after execution] | [Exact invocation without secrets] | [Actual result] | [Artifact/reference] | [Failure/skip/none] |
