# UI design: [feature name]

<!-- Fill this companion after the user outcomes in spec.md are defined. Keep
only applicable views/states. Remove this guidance and all unresolved placeholders
before review. This document specifies behavior and design references, not a new
frontend framework or design system. -->

## References and boundaries

| Concern | Reference |
| --- | --- |
| Feature behavior | `spec.md` requirements [IDs] |
| Design reference | [Figma/frame, screenshot, or existing screen reference] |
| Existing components and tokens | [repository paths and component/token names] |
| API/data contract | [authoritative contract path and version, where applicable] |
| Accessibility target | [existing project target or applicable requirement] |

## User flow and navigation

| Step | View or component | User action | Result and next state |
| --- | --- | --- | --- |
| 1 | [entry view] | [action] | [visible result and navigation] |
| 2 | [next view] | [action] | [completion or recovery path] |

Entry points: [route, parent view, or trigger]. Exit and back behavior:
[destination and retained/discarded state]. For a navigable view, define deep
links and whether filters, sorting, pagination, or a selected record are represented
in the URL. Define refresh behavior where users need to resume a view.

## Views and states

<!-- Retain the states users can encounter. Do not invent a new state just to
complete this table. Include the required text/copy where wording affects behavior. -->

| View/state | Trigger | Visible content | Available actions | Focus or announcement |
| --- | --- | --- | --- | --- |
| [view] / loading | [initial request] | [loading treatment] | [allowed actions] | [focus/live-region behavior] |
| [view] / empty | [successful response without records] | [empty-state message] | [next action] | [behavior] |
| [view] / ready | [data available] | [content and selection] | [actions] | [behavior] |
| [view] / invalid input | [validation failure] | [field and summary messages] | [correction] | [error association/focus] |
| [view] / request failure | [failed read or mutation] | [failure message and retained data] | [contract-safe recovery] | [behavior] |
| [view] / saving | [mutation submitted] | [progress and retained values] | [duplicate-submission behavior] | [behavior] |

Additional relevant states: <permission denial, stale data, disabled feature,
unsaved changes, or other states required by spec.md>. Define what data is retained
after each failure and what happens when a newer request completes before an older
one. Any retry or resubmission must follow the API's documented mutation semantics.

## Components and state ownership

| Component | Existing/new path | Responsibility | State owner | Inputs and emitted actions |
| --- | --- | --- | --- | --- |
| [component] | [path] | [responsibility] | [local/shared/route/server owner] | [interface] |

Reuse: [existing primitives and patterns]. Shared state boundaries:
[what is owned locally, by a route, or by an existing store]. Describe how the
screen receives authoritative server values and when displayed data is refreshed
or invalidated. Keep business validation on its authoritative side of the contract.

## Forms and validation

| Field | Control and label | Required/default | Validation and message | Contract mapping |
| --- | --- | --- | --- | --- |
| [field] | [control/accessible label] | [rule] | [rule and error text] | [request field] |

Submission behavior: <validation timing, submit availability, progress, successful
completion and retained state>. Distinguish client feedback from server rejection.
Define applicable formatting, locale, date/time-zone, precision, and empty-value
handling rather than relying on implicit browser or API conversions.

## Layout and interaction details

| Concern | Required behavior |
| --- | --- |
| Layout | [content order, grouping, density, and sizing rules] |
| Responsive behavior | [supported widths and layout changes, using existing breakpoints] |
| Tokens and variants | [existing spacing, color, typography, and component variants] |
| Keyboard | [tab order, activation, shortcuts where required, and escape/back behavior] |
| Focus | [initial focus, modal containment if relevant, and restoration after actions] |
| Labels and semantics | [names, roles, descriptions, error associations, and announcements] |
| Visual communication | [contrast/readability and alternatives to color-only meaning] |

For motion, large datasets, or media-heavy views, describe only the applicable
requirements: <reduced-motion behavior, rendering limits, image handling, or other
measurable concerns>. Record numeric performance targets only when they come from
a feature requirement or an established project budget.

## Acceptance mapping

| Requirement/scenario | UI state or interaction | Verification method | Expected result |
| --- | --- | --- | --- |
| [ID] | [state/action] | [component/integration/browser/manual check] | [observable outcome] |

Execution results belong in the feature's verification evidence after the checks
run. This table defines expected coverage, not a passing test report.
