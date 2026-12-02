# Database contract: [Feature name]

<!-- Use this companion for behavior that cannot be understood from the field
and key dictionary alone. Remove unused sections and all authoring comments. -->

## Contract boundary

[Name the authoritative store and callers. State which guarantees are enforced
by its schema and which belong to a service, operator or external system.]

The authoritative fields and relationships are in the
[data model](../data-model.md). This contract defines their behavior across writes,
transactions and reads without duplicating the dictionary.

## Operations and atomicity

| Operation | Preconditions | Atomic changes | Visible result | Failure behavior |
| --- | --- | --- | --- | --- |
| [Operation] | [Required current state/ownership] | [Rows or documents that must change together] | [When readers can observe it] | [Rollback/rejection/partial outcome if explicitly supported] |

[Identify the transaction owner. Describe supported multi-statement corrections,
commit-time validation, and behavior when a dependency or constraint fails. If
partial progress is intentional, specify the independent commit/checkpoint units.]

## Validation timing

| Invariant | At statement/save | At commit or workflow transition | Enforcement owner |
| --- | --- | --- | --- |
| [Rule] | [Required condition] | [Required final condition] | [Named constraint/guard/application boundary] |

[Specify the effect of changes to parent metadata and movement/deletion of child
rows. Revalidate every affected owner where required; do not check only the NEW
owner when the OLD owner can lose a required child. State which intermediate
states are permitted within a transaction and which committed states are valid.]

## Lifecycle and deletion

| Current state | Action | Next state | Required guard | Retained data |
| --- | --- | --- | --- | --- |
| [State] | [Action] | [State] | [Invariant] | [Preserved identity/history or removal] |

[Add a state diagram only if multiple states make the lifecycle easier to review.
Describe normal deletion and administrative retention separately where relevant.
Do not invent history, approval or soft-delete states that the feature does not
need.]

## Concurrent access

| Scenario | Required outcome | Mechanism and owner | Verification |
| --- | --- | --- | --- |
| [Concurrent writers/readers] | [One winner/retry/consistent read/other] | [Existing isolation, constraint, revision or lock protocol] | [Actual engine and connection arrangement] |

[State the supported isolation and any required lock order before DML. Identify
OLD/NEW ownership checks, stale-write behavior, bounded waits/retries, and what
readers pin or snapshot if applicable. Explain the guarantee without treating an
application convention as a database-enforced constraint.]

## Retry and error behavior

| Failure | Stable diagnostic boundary | Retry allowed | Caller obligation |
| --- | --- | --- | --- |
| [Known integrity/concurrency failure] | [Constraint, error category or existing interface] | [Condition] | [Reread, rollback, correction or no retry] |

[Define idempotency only where repeated execution must be recognized. Separate
business identity from generated row IDs and payload checksums. Do not map errors
to a new HTTP contract unless this feature owns that interface.]

## Access, attribution and operations

[Specify relevant roles and permitted writes using existing project conventions.
Describe audit/version behavior for actual write paths, including whether direct
SQL runs application hooks. Reference secrets/configuration by their approved
location; do not include credentials.]

## Verification

[Link acceptance cases covering normal writes, invalid final states, relevant
races, deletion/history and failure atomicity. State prerequisites and required
engine behavior. Keep planned evidence distinct from execution results.]
