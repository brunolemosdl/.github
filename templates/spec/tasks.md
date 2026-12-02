# Tasks: [feature name]

- Spec: [spec.md](spec.md), plan: [plan.md](plan.md)
- Issue: #[n]

<!-- Ordered. One task is about one commit. `[P]` marks a task that can run in parallel with
the one before (other files, no dependency). `[US1]` names the user story it serves. Give the
exact paths. Delete the phases that do not apply. -->

## Phase 1: Foundation

<!-- What every story needs: schema, configuration, shared modules. -->

- [ ] T001 [description] in `[path]`
- [ ] T002 [P] [description] in `[path]`

**Checkpoint:** [what is true before any story starts]

## Phase 2: User story 1, [title] (P1)

**Goal:** [what the story delivers]

- [ ] T003 [US1] Test the rule BR-001, `[test name]`, in `[path]`
- [ ] T004 [US1] [Implementation] in `[path]`

**Checkpoint:** story 1 works on its own; its acceptance scenarios pass.

## Phase 3: User story 2, [title] (P2)

- [ ] T005 [US2] [...]

## Phase 4: Finish

- [ ] T006 Docs: README, `CLAUDE.md` or `docs/` where behaviour or commands changed
- [ ] T007 Spec status set to Shipped
