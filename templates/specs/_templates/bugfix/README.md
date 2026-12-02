# Bug-fix specification profile

Use this profile for a reproducible defect with a bounded correction. Start with
the core documents and keep them short. A bug fix does not need an architecture
record, separate data model or large test matrix unless the actual change needs
one.

## Files to copy

The destination is `docs/specs/[domain]/[feature]/`.

| Source relative to this directory | Destination | Use |
| --- | --- | --- |
| `../core/README.md` | `README.md` | Navigation and current review status |
| `../core/spec.md` | `spec.md` | Expected behavior and reproducible acceptance conditions |
| `../core/plan.md` | `plan.md` | Verified failure mechanism and bounded correction |
| `../core/tasks.md` | `tasks.md` | Fix, focused verification and necessary integration work |
| `../core/verification.md` | `verification.md` | Optional for several environments or a substantial regression matrix |

No additional bugfix companion is required. Add a relevant domain companion only
when the correction changes a persistent model, API contract, UI flow or deployment
boundary.

## Write the feature documents

### spec.md

State the expected behavior, affected users or callers, and the concrete trigger.
Include a minimal reproduction with inputs, preconditions and observable outcome.
A current defect and its reproduction are relevant engineering facts; a chat
transcript or debugging chronology is not.

Use acceptance cases that establish the corrected behavior and relevant nearby
boundaries. Avoid expanding a bug fix into unrelated redesign or cleanup.

### plan.md

Identify the verified root cause and exact affected paths. Separate confirmed
repository evidence from a hypothesis requiring investigation. Explain the
smallest coherent correction, compatibility impact and material risks. If the
cause is not yet established, include a bounded investigation task instead of
presenting a guessed implementation as fact.

### tasks.md

Create concrete tasks for reproduction/diagnosis when still needed, the correction,
and meaningful regression verification. Put integration or rollout work after
its real prerequisites. Do not label changes in the same shared implementation
file as parallel merely because different people can start them.

## Acceptance example

Given a repeated request with the same documented idempotency key, the operation
returns its original result without creating a second business record. A different
key still performs an independent operation. The plan identifies the actual cause
and the regression check verifies behavior rather than reproducing the new code.

Replace the example with the real defect. Record commands, environment, failures
and skips after execution; a described test is not proof that it has passed.
Documentation-only corrections generally need focused content/link checks rather
than a new runtime test suite.

[Core templates](../core/README.md) · [Template selection](../README.md)
