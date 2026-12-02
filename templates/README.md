# Templates

Copied into a repository when a spec or an ADR is written. Rules for when each is needed are in
[`ENGINEERING.md`](../ENGINEERING.md) (sections 4 and 5).

| Template | Copy to |
|---|---|
| [`spec/spec.md`](spec/spec.md) | `docs/specs/<NNN>-<slug>/spec.md` |
| [`spec/plan.md`](spec/plan.md) | `docs/specs/<NNN>-<slug>/plan.md` |
| [`spec/tasks.md`](spec/tasks.md) | `docs/specs/<NNN>-<slug>/tasks.md` |
| [`adr.md`](adr.md) | `docs/adr/<NNNN>-<slug>.md` |

Replace every `[placeholder]`, delete the comments and the sections that do not apply.

## Source

Adapted from GitHub Spec Kit, release `v1.4.6` (tag commit `644715075d99`, 2026-12-01):
`templates/spec-template.md`, `plan-template.md`, `tasks-template.md` and
`constitution-template.md` of `github/spec-kit`.

| Spec Kit | Here |
|---|---|
| `/speckit-constitution`, `memory/constitution.md` | `ENGINEERING.md`, the Tenebris Forge handbook and the repository's `CLAUDE.md`; not written per repository |
| `/speckit-specify`, `/speckit-clarify` | `spec.md`, with `[NEEDS CLARIFICATION: ...]` answered before the plan |
| `/speckit-plan` | `plan.md`; research, data model and contracts are sections of it, not separate files |
| `/speckit-tasks` | `tasks.md` |
| `/speckit-analyze` | The review of the spec pull request |
| `/speckit-implement` | The implementation pull request |
| `specs/###-feature-name/` | `docs/specs/<NNN>-<slug>/`, `<NNN>` being the issue number |

Trimmed: the "Constitution Check" became "Standard check"; optional test tasks and "write the
tests first, make them fail" were replaced by the test policy (tests of business rules, named
after the rule); the option trees of source layouts, the separate `research.md`,
`data-model.md`, `quickstart.md` and `contracts/` files, and the checklist template were dropped.
