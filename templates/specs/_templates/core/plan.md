<!-- Describe HOW the specification fits this repository. Replace placeholders,
verify project facts, remove unused sections and this guidance before review. -->
# [FEATURE NAME] implementation plan

[Specification](spec.md)

## Approach

[Describe the intended architecture and main implementation approach. Include the
necessary current rationale and trade-offs without repeating interview history.]

## Technical context

| Concern | Current repository context | Source |
| --- | --- | --- |
| Language/runtime | [verified version or supported range] | [repository path] |
| Architecture and affected components | [existing boundary and extension point] | [repository path] |
| Dependencies and storage | [relevant existing dependencies, or not applicable] | [repository path] |
| Validation | [supported tooling/environment] | [repository path] |

## Design

[Describe the component responsibilities and interactions. Link a data model,
interface contract, UI design, or operational companion when its detail warrants
its own file. Keep one authoritative definition for each contract.]

### State and failure behavior

[Specify relevant transitions, transaction boundaries, validation, error handling,
retries, concurrency, and recovery. Remove concerns that do not apply.]

### Compatibility and integration

[Identify providers/consumers, existing behavior retained, contract versions,
required coordination, and any migration or rollout ordering.]

## Files and change boundaries

| Path | Existing/new | Planned change | Requirement |
| --- | --- | --- | --- |
| `[actual repository path]` | [existing or new] | [bounded change] | FR-001 |

## Implementation sequence

1. [Establish a prerequisite or contract, with an expected outcome.]
2. [Implement the behavior using the existing project patterns.]
3. [Integrate and verify the complete behavior.]

[Use tasks.md for the executable task breakdown. Identify real dependencies and
parallel editing boundaries without repeating every task here.]

## Validation approach

| Check | Environment | Required evidence |
| --- | --- | --- |
| [meaningful check or test] | [local, browser, disposable DB, service fixture, or CI] | [observable result] |

[Record exact repository commands when known. Never copy commands from another
project or claim planned checks have already passed. Detailed scenarios and actual
results can live in verification.md when that companion is used.]

## Rollout and recovery

[Describe applicable deployment/migration ordering, compatibility window, failure
recovery, and rollback. For a change without rollout impact, state that briefly
and remove irrelevant operational boilerplate.]

## Implementation risks

| Risk or remaining uncertainty | Impact | Treatment |
| --- | --- | --- |
| [specific implementation concern] | [effect on the feature] | [concrete mitigation or resolution] |
