<!-- Optional detailed verification companion. Use meaningful, proportionate
checks for this feature. Keep planned checks separate from executed evidence. -->
# [FEATURE NAME] verification

[Specification](spec.md) · [Implementation plan](plan.md)

## Environment

[State the required test/runtime versions, fixtures, isolation, accounts or roles,
and prerequisites. Use nonproduction data and avoid credentials in documentation.]

## Planned checks

| ID | Requirement | Scenario/action | Expected outcome | Environment |
| --- | --- | --- | --- | --- |
| V-001 | FR-001 | [main behavior] | [observable result] | [environment] |
| V-002 | FR-002 | [material failure or boundary case] | [error and preserved behavior] | [environment] |

[Add only checks that provide useful evidence: unit, integration, contract,
database, browser, accessibility, migration, operational, or manual review as
appropriate. A check at one layer must not be presented as proof for another.]

## Commands or manual procedure

```text
[exact repository-supported command or reproducible manual steps]
```

[Describe prerequisites and expected artifacts. If a command is not yet verified,
state that explicitly instead of presenting it as executed.]

## Execution evidence

| Date | Check/command | Environment/version | Result | Evidence or limitation |
| --- | --- | --- | --- | --- |
| [YYYY-MM-DD] | [check or exact command] | [actual environment] | [Passed / Failed / Not run / Not applicable] | [recorded result, failure, or reason] |

## Remaining gaps

| Gap | Impact | Next action |
| --- | --- | --- |
| [unverified behavior or failed check] | [practical limit of the evidence] | [concrete follow-up] |

[Remove the empty gaps section when there are none. Do not replace missing
execution evidence with a generic statement that the feature is fully tested.]
