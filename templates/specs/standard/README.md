# Specification guide

Specifications describe the intended behavior of a feature and the engineering
work needed to deliver it. They are maintained in the repository for product
owners, developers, reviewers, and coding assistants.

This guide adopts the separation used by GitHub Spec Kit: **specification,
implementation plan, and implementation tasks**. It uses ordinary Markdown and
the repository's existing conventions. No framework installation or coding-agent
integration is required. The [reference notes](references.md) explain the sources
and the practices adopted here.

## Feature structure

Use `docs/specs/<domain>/<feature>/` with stable, descriptive names. Start with
three documents and a short index:

| File | Authoritative content |
| --- | --- |
| `README.md` | Purpose, document navigation, and one feature review status |
| `spec.md` | What the feature must do, its boundaries, requirements, scenarios, and acceptance outcomes |
| `plan.md` | How it fits the actual repository: architecture, contracts, files, dependencies, rollout, and validation approach |
| `tasks.md` | Bounded implementation work, requirement references, dependencies, and verification |

Add companions only when they make the feature easier to implement or review:

| Companion | Use when |
| --- | --- |
| `data-model.md` | Entity, field, relationship, and constraint detail would overload the plan |
| `contracts/` | A provider/consumer interface needs an authoritative agreement, such as HTTP, events, files, database access, or a library interface |
| `verification.md` | Acceptance scenarios, environment requirements, and execution evidence need a dedicated document |
| ADR | A significant architectural choice needs durable context and consequences beyond the feature's brief design rationale |

The [template index](../_templates/README.md) lists the core templates and domain
profiles. Profiles extend the core; a feature can combine profiles without copying
another set of `spec.md`, `plan.md`, and `tasks.md`.

## Writing requirements

Write the current intended behavior directly. A reader must be able to understand
and implement the feature without the discussion that produced the document.

- State the problem, expected outcome, included work, and real exclusions.
- Give requirements stable identifiers and testable outcomes. Distinguish required
  behavior from optional behavior with explicit language.
- Put technical detail in the plan and its authoritative companions. Reference a
  field dictionary or contract rather than maintaining conflicting copies.
- Specify relevant failure cases and observable behavior, not just successful
  data shapes. Use concrete examples where they resolve ambiguity.
- Record constraints that actually apply: existing architecture, compatibility,
  data integrity, permissions, deployment, performance, or operating conditions.
- Resolve blocking ambiguities before presenting a design as ready to implement.
  Keep genuine unresolved issues explicit with their effect and responsible role.
- Remove interview questions, conversation summaries, prompts, obsolete alternatives,
  and template instructions from the completed feature documents.

Required design rationale belongs briefly in `plan.md`. A list of answers to an
interview is not an architecture decision record. An ADR covers one material
architectural choice using current context, the decision, and consequences.

## Repository integration

Use repository files as evidence for paths, loaders, APIs, dependencies, commands,
and architectural boundaries. A specification for a change does not need to
re-document the entire existing system.

Describe exact implementation paths where known. Label planned new files as new;
do not present them as existing code. For migrations, discover the current head
at implementation time and describe forward/rollback behavior. Keep established
repository instructions authoritative rather than copying a generic rulebook into
each feature.

A shared interface has one authoritative owner. Record the source and version
that consumers use, and specify behavior, validation, errors, and compatibility.
Choose an appropriate contract format; a separate registry or machine-readable
schema is not required for every interface.

## Implementation tasks

Each task names a bounded result, the files it affects, related requirements,
dependencies, and a useful verification step. Keep tightly coupled changes together.
Split independent work where the contracts are already clear.

Use `[P]` only for tasks that can run at the same time: dependencies are satisfied,
files or editing boundaries do not conflict, and neither task needs the other's
unfinished contract. Shared test resources or migrations can also prevent parallel
execution. A label alone does not establish independence.

## Verification and evidence

Choose checks proportionate to the behavior and risk. Database constraints need
real database evidence; a UI interaction may need a browser check; a text correction
may need only link/content review. Do not require a test type merely to fill a
checklist, and do not treat tests that repeat implementation details as useful proof.

Planned checks state their environment and expected outcome. Executed evidence
records the actual command or manual action, environment, result, and remaining
limitations. A documentation review is not evidence that runtime tests passed.

## Review status and maintenance

The feature README carries the review status, initially `In review`. Other files
link to it instead of maintaining separate approval claims. Move the status to
`Ready for implementation` only through the team's normal review process, and to
`Implemented` only when implementation evidence exists. These labels describe the
work; they do not introduce an additional approval process.

Maintain the feature as a living specification. Update intended behavior and
reconcile its plan, tasks, contracts, and verification together. Git retains change
history; the active specification contains the current design. Keep necessary
migration/compatibility information where implementation depends on it.

Use the [review checklist](review-checklist.md) before sharing a specification.
