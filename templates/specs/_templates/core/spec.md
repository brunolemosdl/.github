<!-- Describe WHAT and WHY. Replace placeholders with current intended behavior.
Remove guidance and irrelevant sections; place implementation design in plan.md. -->
# [FEATURE NAME] specification

## Purpose

[State the concrete need, who or what benefits, and the expected outcome. Use a
short example when it explains the feature better than an abstract description.]

## Scope

| Included | Excluded |
| --- | --- |
| [bounded capability or deliverable] | [related capability outside this change] |

## Scenarios and acceptance

### SC-001: [Primary scenario]

[Describe the interaction or engineering operation in plain language.]

| Given | When | Then |
| --- | --- | --- |
| [initial state] | [action or event] | [observable expected result] |

### SC-002: [Material failure or boundary scenario]

| Given | When | Then |
| --- | --- | --- |
| [boundary or invalid state] | [action or event] | [error/result and preserved state] |

## Requirements

| ID | Required behavior | Acceptance reference |
| --- | --- | --- |
| FR-001 | [specific observable requirement] | SC-001 |
| FR-002 | [specific validation, compatibility, or failure requirement] | SC-002 |

[Use explicit MUST/MAY wording where optionality matters. Reference authoritative
companions for detailed fields or contracts instead of duplicating their definitions.]

## Key concepts

| Concept | Meaning and ownership |
| --- | --- |
| [entity, state, role, or interaction] | [meaning needed to understand the requirements] |

## Constraints and dependencies

- [Existing behavior or contract that must remain compatible.]
- [Relevant authorization, data integrity, accessibility, operational, or performance requirement.]
- [External dependency or condition required for the feature to work.]

## Edge cases

| Case | Required behavior |
| --- | --- |
| [empty, missing, duplicate, invalid, concurrent, unavailable, or boundary input] | [observable outcome] |

## Completion criteria

- [Observable result that demonstrates the feature is complete.]
- [Required verification evidence appropriate to the change.]

<!-- Include genuine unresolved issues only while necessary. Identify the missing
behavior, its effect, and who resolves it. Remove resolved questions, interview
history, and speculative requirements from the completed specification. -->
