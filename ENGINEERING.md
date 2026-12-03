# Engineering rules

What the work looks like in every repository of `brunolemosdl` and `tenebris-forge` listed in
[`repos.json`](repos.json). Set by Bruno on 2026-12-02. [`CONTRIBUTING.md`](CONTRIBUTING.md) says
how work moves (issues, branches, commits, pull requests, merge). The Tenebris Forge handbook
(`tenebris-forge/handbook`) adds the company's practices (code design, security, UI) and links
here for everything below; where they differ, this file wins.

## 1. Scope

| Project | Follows |
|---|---|
| Bruno's own repositories (Forja, the company, this one) | All of this file |
| PNLD SARE | SARE's own commit, branch, merge request and code patterns, as in its repositories. Not this file |
| Research (the master's and the papers' code) | Language, naming, code style and README; its own layout for experiments and papers; specs and changelog only when useful |
| Personal projects | All of this file, lighter: a spec only when it helps, tests of the rules that matter |

## 2. Language

| What | Language |
|---|---|
| Everything inside a repository: code, identifiers, data and database names, comments, commits, issues, pull requests, docs, specs, research, configuration, prompts and agent rules | English |
| What Bruno reads from his own systems: Forja's app, the WhatsApp bot, MCP answers, the reviews and summaries written for him | Portuguese, from one messages module per app, never strings spread through the code. A prompt is English and tells the model to answer in Portuguese |
| What people see in a Tenebris Forge product | `pt-BR` (default) and English through i18n dictionaries that take a new language without code changes. No user-facing string outside them |
| Data received from outside (bank descriptions, mail, messages, API payloads) | Stored as received, never translated. Only the names around it are English |

## 3. Layout and naming

Every repository has the same top level; the stack decides the rest. The tree explains the
project at a glance: a reader knows what each folder holds from its name.

```
README.md  CHANGELOG.md  CLAUDE.md  REVIEW.md  CODEOWNERS
docs/        state.md, <topic>.md, adr/, specs/ (section 6)
src/         or the stack's layout
tests/       where the stack keeps tests apart
scripts/     commands people and CI run
.github/workflows/
```

A repository with several deployable parts (Forja: `core/`, `app/`, `whatsapp/`, `infra/`) has
one folder per part, each with its own short `README.md`.

**Short names.** Files, modules and folders have one word (`ledger.py`, `routines/`,
`billing.ts`); two words only when one would be ambiguous (`raw-store/`, `rate_limit.py`).
Names say what a thing is or does, without abbreviations a newcomer must decode.

| Language or kind | Convention |
|---|---|
| Python | `snake_case` functions, variables and modules; `PascalCase` classes; `UPPER_SNAKE` constants (PEP 8) |
| TypeScript | `camelCase` values and functions; `PascalCase` types, classes and components; lowercase file names (`ledger.ts`, `case-card.tsx` when two words are needed) |
| Go | Go's conventions: `MixedCaps`, exported names capitalised, short lowercase package names, `gofmt` |
| SQL | `snake_case` tables, columns, functions and policies; tables plural |
| Environment variables | `UPPER_SNAKE` |
| Folders and docs | Lowercase; a hyphen only when two words are unavoidable. Only the conventional root files are upper case (`README.md`, `CHANGELOG.md`, `CLAUDE.md`, `REVIEW.md`, `CONTRIBUTING.md`, `LICENSE`, `DESIGN.md`) |

## 4. Code style and tooling

- **Python:** every module, class and public function has a docstring that says what and why.
  No inline comments: what a comment would say goes in the docstring or a better name.
- **Lint, format and type checks in every stack**, configured in the repository and run in CI
  on every pull request:

  | Stack | Tools |
  |---|---|
  | Python | `ruff check` (with the docstring rules `D`) and `ruff format`; `mypy` |
  | TypeScript | `eslint`, `prettier --check`, `tsc --noEmit` |
  | Go | `gofmt -l` (no output), `go vet` |
  | SQL | A formatter and linter such as `sqlfluff`, with the database's dialect |
  | Markdown | `markdownlint` |

- A lint or type rule is disabled only on the line that needs it, naming the rule
  (`# noqa: E501`, `# type: ignore[arg-type]`); such directives are the only comments Python
  code carries.

## 5. README and changelog

**README.md**, up to 100 lines, in this order, leaving out what does not apply: name and one
sentence; run; test (the command CI runs); deploy (or a link to `docs/operations.md`); layout
(a short table of the top-level folders); docs (links). No badges beyond CI, no roadmap, no
marketing, no trace of AI tooling.

**CHANGELOG.md** in every repository, in [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/)
format: newest first, sections Added, Changed, Deprecated, Removed, Fixed, Security, ISO dates.
**No pull request edits it**: parallel pull requests all conflicted on it. Pull requests merge by
squash, so their titles are the history, and the release pull request, the file's only writer,
adds the version's section with [`scripts/changelog.py`](scripts/changelog.py) (`feat` Added,
`fix` Fixed, `perf` and `!` Changed, `revert` Removed, the `security` scope Security; `docs`,
`test`, `ci`, `chore`, `style` and `build` left out), edited by hand where a title reads badly
(handbook `quality/release.md` for the apps). A title is therefore written as the changelog line
people will read. Before a repository's first release, what changed lately is
`scripts/changelog.py --since <tag, commit or date>`; the file keeps its older entries under a
line that says from when it is generated.

## 6. Docs

The layout was chosen after a short research, with its sources, in
[`docs/research.md`](docs/research.md):

| Kind | Where | Standard |
|---|---|---|
| State | `docs/state.md`, the entry point: what works and the known limits, current only, no history (Git keeps it). Once it outgrows one screen it becomes an index of `docs/state/<area>.md`, one file per area with one fact per line, so parallel pull requests touch different files. What is in progress and what waits on the owner is never written there: it is read from the issues (`status:in-progress`, `status:needs-owner`) | This file |
| Guides | `docs/<topic>.md`, one kind per page: how-to, reference or explanation | [Diátaxis](https://diataxis.fr/) |
| Decisions | `docs/adr/<NNNN>-<slug>.md`, never rewritten, only superseded | [MADR](https://adr.github.io/madr/), template `templates/specs/_templates/adr.md` |
| Features | `docs/specs/<domain>/<feature>/` (section 7) | GitHub Spec Kit, Bruno's templates |
| Changes | `CHANGELOG.md` | Keep a Changelog |
| Pending work and ideas | GitHub issues (ideas `status:proposed`) and GitHub Projects | Never a file in the repository |

- Plain English, short sentences, tables where they read faster, no em dash.
- A rule lives in one place; others link to it.
- A doc changes in the same pull request as the behaviour it describes.
- Not in a repository: session notes, reports, drafts, plans outside a spec, Bruno's life.
- Old docs are rewritten into this layout during each repository's migration and deleted at the
  end of it. No archive folders: Git keeps the history.

## 7. Specs

Every repository with features keeps Bruno's spec templates (based on GitHub Spec Kit) under
`docs/specs/`, copied from [`templates/specs/`](templates/specs) ([`templates/README.md`](templates/README.md)
says how). A feature lives in `docs/specs/<domain>/<feature>/`:

| File | Says |
|---|---|
| `README.md` | Purpose, links, and the one review status (`In review`, `Ready for implementation`, `Implemented`) |
| `spec.md` | What and why: scope, scenarios with acceptance, requirements (`FR-001`), edge cases |
| `plan.md` | How it fits the repository: design, files, rollout, validation |
| `tasks.md` | Bounded tasks with requirement references, dependencies and checks |
| Companions | Only when they help: `data-model.md`, `contracts/`, `ui-design.md`, `verification.md`, from the profiles |

- Every `feat` has a spec; `plan.md` and `tasks.md` stay short when the feature is small. `fix`,
  `refactor`, `chore`, `docs` and dependency updates need none (the bug-fix profile is for a
  defect that needs a design).
- The spec is kept current while the feature lives; Git keeps its history.
- A significant architecture choice is an ADR (`_templates/adr.md`), not a section of the spec.

## 8. Tests

Tests protect behaviour and are kept current as the software evolves.

- **Unit tests of behaviour:** domain rules, and a component's behaviour (what it shows and does
  for given input and events), tested through its public interface.
- **Integration and end-to-end cases:** the boundaries where rules are enforced (server actions,
  API handlers, database policies and functions against a real database, with the roles that
  must be denied) and the critical journeys. Written as cases and updated when the behaviour
  changes.
- **Named after the rule or case** as a sentence (`test_withdrawal_above_the_daily_limit_is_refused`,
  `it("refuses a withdrawal above the daily limit")`), so the test list reads as the product's
  rules.
- **Not written:** a test per bug (a fix touches a test only when it shows a rule was missing or
  wrong); tests of implementation details (private functions, call counts, internal shapes);
  snapshot tests.
- **Visual review is Bruno's.** Screenshot tools (Arcaforge's `ui-check`) run only at the moments
  a repository's `CLAUDE.md` documents, outside CI and outside the test count.
- **Before the pull request, only what the change reaches**, in about two minutes: lint and
  format of the changed files, and the tests of the changed modules (the test file named after
  each one and those that import it). Never the whole suite locally: CI runs it.
- **In CI, the suites the change reaches**, chosen by path, with the tools of section 4 and the
  build; every suite runs after each merge on the base branch, where two pull requests that break
  each other are caught. Target: a pull request's checks finish in 5 minutes at the median and 7
  at most; a suite that grows past that is made faster (a migrated template database cloned per
  test instead of migrations per test, dependency and image caches, parallel workers), not
  skipped. A test that fails sometimes is fixed or deleted the same day, never retried until
  green.
- Existing tests are rewritten to these rules during each repository's migration.

## 9. Review flow

[`CONTRIBUTING.md`](CONTRIBUTING.md), Review, has the merge rules.

- **Bruno's sessions** implement and merge what he asks. A feature's spec goes in the same pull
  request. Bruno sees a spec first only when he asks; then it goes as below.
- **Autonomous agents** (Forja's night shift on `core`, 01:00 to 07:00; the incident agent on
  `tenebris`, all day) never write a feature's code before Bruno approves its spec:
  1. An issue `status:proposed`, `source:agent`, and a spec pull request
     (`docs(<scope>): [TASK-n] specify <feature>`) with the feature's `README.md`, `spec.md`,
     `plan.md` and `tasks.md`, labelled `source:agent`. It closes that issue.
  2. Bruno merges it, asks for changes or closes it.
  3. Once merged, a second issue (`status:ready`, linking the spec) and the implementation pull
     request, which follows the tasks and also waits for Bruno.
  4. A `fix` during an incident needs no spec; its pull request waits for Bruno.

## 10. AI budget

The Claude Max plan's US$ 100 of API credit a month is the whole API budget of the system:

| Use | US$ a month |
|---|---|
| WhatsApp bot interpretation (Haiku) | 25 |
| Data pipeline extraction and summaries (Haiku) | 35 |
| Knowledge graph | 10 |
| Plans, insights and Sonnet calls | 15 |
| Glasses app (its own API key) | 10 |
| Reserve | 5 |

- Haiku reads and extracts; Sonnet plans and runs long tasks. Gemini (Bruno's Google plan) takes
  high-volume cheap work (transcription, image description, embeddings) once its quality is
  tested.
- **One ledger** on `core`, kept by Forja, records every model call and every agent run (time,
  use or agent, host, repository, issue, model, tokens, cost, outcome); the `tenebris` agent
  writes to it over the tailnet.
- **Caps** per use and per agent live in the ledger's configuration. Nothing starts past its
  cap; an agent that hits a cap or a Claude Code usage limit stops, leaves the issue queued with
  one comment saying why and when it resumes.
- **Claude Code agents** share Bruno's subscription: his sessions first and never limited by the
  ledger; the night shift only in its window; the incident agent with a smaller quota; both stop
  before the weekly limit. The weekly review reads the ledger and adjusts the caps.

## 11. Cost

Every paid resource (servers, domains, mailboxes, storage, APIs, subscriptions) is justified by
its cost and benefit, and listed with both. A monthly cost review proposes cuts; Bruno approves
each one. A new paid resource, or more spend on one, waits for Bruno.
