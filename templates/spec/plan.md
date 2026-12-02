# Plan: [feature name]

- Spec: [spec.md](spec.md)
- Issue: #[n]
- Date: [YYYY-MM-DD]

<!-- How the spec is built. Keep it to what a reviewer needs to accept the approach. -->

## Summary

[The main requirement and the approach, in three lines.]

## Technical context

| | |
|---|---|
| Language and version | [Python 3.12, TypeScript 5.x] |
| Main dependencies | [Next.js, Supabase, FastAPI] |
| Storage | [Postgres, files, none] |
| Tests | [pytest, vitest, pgTAP] |
| Runs on | [`core`, `tenebris`, browser] |
| Limits | [p95 under 200 ms, memory, offline] |

## Standard check

<!-- Must pass before the code starts. Explain any "no" under Exceptions. -->

- [ ] Language: English inside; user-facing text in the product's languages (ENGINEERING.md, 1)
- [ ] Layout and names follow the repository and ENGINEERING.md, 2
- [ ] Tests cover the spec's business rules, named after them; no UI, snapshot or implementation tests (ENGINEERING.md, 6)
- [ ] Security: the handbook's checklist for what it touches (auth, money, admin, data, webhooks, secrets, dependencies)
- [ ] Secrets: only through `secret` and SOPS (SECRETS.md)
- [ ] No new dependency, or its reason, version pin and maintenance are below
- [ ] Rollback: how to undo it, including data and deploy

## Design

<!-- The decisions: data model, interfaces, flows. Prefer a short table or list. Name the
alternatives rejected when the choice was not obvious; a lasting one becomes an ADR. -->

### Data

[Tables, columns, migrations; backward compatible with the running code.]

### Interfaces

[Endpoints, actions, events, commands, with inputs, outputs and errors.]

## Files

```text
[path/to/new-or-changed-file]   [what changes]
```

## Risks

- [What could break, and how it is noticed.]

## Exceptions

<!-- Only if a box of the standard check is not ticked. -->

| Rule not followed | Why it is needed | Simpler option rejected because |
|---|---|---|
