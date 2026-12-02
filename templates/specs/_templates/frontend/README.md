# Frontend specification profile

Use this profile for a page, form, navigation flow, interactive component, or
client-side behavior. It extends the shared specification structure with the
screen states and interaction details needed to implement and review a UI.

## Files to use

Create `docs/specs/[domain]/[feature]/` and copy these templates into it.

| Source template | Destination | Use |
| --- | --- | --- |
| [Core README](../core/README.md) | `README.md` | Feature navigation and its review status |
| [Core specification](../core/spec.md) | `spec.md` | User outcomes, scope, acceptance scenarios, and edge cases |
| [Core plan](../core/plan.md) | `plan.md` | Existing routes/components, client data integration, and implementation approach |
| [Core tasks](../core/tasks.md) | `tasks.md` | Concrete work, paths, dependencies, and validation |
| [UI design](ui-design.md) | `ui-design.md` | Screen states, interactions, forms, layout, and accessibility |
| [Core verification](../core/verification.md) | `verification.md` | Optional detailed test matrix for a larger flow |

For a small component change, the relevant UI details can remain in `spec.md`
and `plan.md`; a separate `ui-design.md` is useful when multiple views or states
would make those files hard to review. Copy the core files once, fill the
placeholders, and remove template guidance and inapplicable sections.

## Content to add

| Document | Frontend content |
| --- | --- |
| `spec.md` | User goal, entry/exit points, visible behavior, validation outcomes, error recovery, and supported device/input needs |
| `plan.md` | Actual route/component paths, existing design-system components/tokens, state ownership, data fetching/mutations, contract links, and relevant build/test commands |
| `tasks.md` | Bounded UI work tied to requirements, with actual file paths and prerequisite contracts/components |
| `ui-design.md` | Authoritative view/state/interaction details and links to approved visual references where available |

Describe results in `spec.md` without choosing a framework merely to fill the
template. Record the implementation choices that fit the repository in `plan.md`.
Link to the authoritative API contract rather than redefining its response and
error schemas inside the UI document.

## Acceptance and validation

Write outcomes that a reviewer can observe. For example: when a save fails, the
form retains the entered values, identifies the failure, and permits an appropriate
recovery action. Define the loading, empty, success, validation, and failure states
that the feature actually exposes; include access-denied or unsaved-change behavior
when relevant.

Choose checks that address the change's risks: component behavior for a local
interaction, integration tests for contract/state transitions, and browser checks
for a critical end-to-end flow. Include keyboard operation, labels, focus changes,
and responsive layout in the acceptance criteria where they affect the feature.
A visual snapshot alone does not verify interaction or accessibility behavior.
Report executed checks separately from the planned acceptance matrix.

## Dependencies and parallel work

Independent views or components can proceed in parallel after their shared state,
design tokens, and API contracts are defined. Work that edits the same router,
state module, or component should be sequenced or have a named integration owner.
Mark a task `[P]` only when its files and prerequisites support independent work.
Mocks used before an API implementation must reflect its documented contract.

[Specification standard](../../standard/README.md) · [All template profiles](../README.md)
