# Engineering rules

How code, docs, specs and tests are written in every repository of `brunolemosdl` and
`tenebris-forge` listed in [`repos.json`](repos.json). Set by the owner on 2026-12-02.
[`CONTRIBUTING.md`](CONTRIBUTING.md) says how work moves (issues, branches, commits, pull
requests); this file says what the work looks like. The Tenebris Forge handbook
(`tenebris-forge/handbook`) adds the company's practices (code design, security, UI) and must not
contradict this file; where it does, this file wins until the handbook is fixed.

Research repositories (the dissertation's and the papers' code) follow sections 1, 3 and 4 only.

## 1. Language

| What | Language |
|---|---|
| Everything inside a repository: code, identifiers, database names, comments, commits, issues, pull requests, docs, specs, configuration, prompts and rules given to agents | English, always |
| What people see in a Tenebris Forge product (Arcaforge, the site, every new product) | Portuguese (`pt-BR`, the default) and English, through i18n dictionaries that take a new language without code changes. No user-facing string outside them |
| What Bruno sees from Forja: the app, the WhatsApp bot, and every answer from its MCP, Claude or another agent | Portuguese only. The strings live in one place per app (a messages module), not spread through the code |
| Data received from outside (bank descriptions, e-mails, messages, API payloads) | Stored as received, never translated. Only the names around it (tables, columns, keys) are English |

A prompt that makes an agent answer Bruno is written in English and tells it to answer in
Portuguese.

## 2. Repository layout and naming

Every repository has the same top level; the stack decides what goes under its source folder.

```
README.md          what it is, how to run, test and deploy it (section 3)
CLAUDE.md          rules for agents: commands, layout, pitfalls; links, never copies, this standard
REVIEW.md          what failure looks like here (CONTRIBUTING.md, Review)
CODEOWNERS
docs/
  specs/<NNN>-<slug>/spec.md, plan.md, tasks.md
  adr/<NNNN>-<slug>.md
  <topic>.md       optional: architecture.md, operations.md, one topic each
src/               or the stack's layout (below)
tests/             where the stack keeps tests apart (section 5)
scripts/           commands people and CI run
.github/workflows/
```

| Stack | Source layout |
|---|---|
| Python | `src/<package>/` with `tests/` beside `src/` |
| Next.js | The framework's folders at the top level (`app/`, `components/`, `server/`, `domain/`, ...), as the repository's `CLAUDE.md` says |
| Several deployable parts (Forja: `core/`, `app/`, `whatsapp/`, `infra/`) | One folder per part at the top level, each with its own short `README.md` and the layout of its stack |

Naming:

- Repositories, folders and doc files: lowercase, English, words joined by hyphens
  (`docs/operations.md`). Only the conventional root files are upper case: `README.md`,
  `CLAUDE.md`, `REVIEW.md`, `CONTRIBUTING.md`, `CHANGELOG.md`, `LICENSE`, `DESIGN.md`.
- Code files and identifiers follow the language's convention (PEP 8 for Python, the repository's
  lint rules for TypeScript). Database objects in `snake_case`; environment variables in
  `UPPER_SNAKE_CASE`.
- Names say what a thing is or does, without abbreviations a newcomer must decode.
- `<NNN>` of a spec is the issue number that asked for it, padded to three digits
  (`docs/specs/042-pix-limit/`). `<NNNN>` of an ADR is the next free number.

## 3. README

One `README.md` per repository (and per deployable part), at most 100 lines, in this order;
leave out a section that does not apply:

1. **Name and one sentence** saying what it is and for whom.
2. **Run**: the commands to install and run it locally, copied from what works.
3. **Test**: the command that runs the checks CI runs.
4. **Deploy**: where it runs and how a change reaches it, or a link to `docs/operations.md`.
5. **Layout**: a short table of the top-level folders.
6. **Docs**: links to `docs/`, the specs and the ADRs.

No badges beyond the CI status, no changelog, no roadmap, no marketing copy, no trace of AI
tooling.

## 4. Docs

- Short and direct: plain English, short sentences, no em dash, tables where they read faster
  than prose. One topic per file.
- Link, never copy: a rule lives in one place (this standard, the handbook, or the repository's
  `CLAUDE.md`); others point to it.
- A doc changes in the same pull request as the behaviour it describes.
- A lasting choice between alternatives is an ADR (`docs/adr/`, template
  [`templates/adr.md`](templates/adr.md)); an ADR is never rewritten, only superseded by a new
  one.
- A feature is described by its spec (section 5); the spec stays in `docs/specs/` after it ships
  as the record of what was asked and why.
- Not in a repository: session notes, reports, drafts, state of the owner's life or work. They go
  to the vault or to the issue.

## 5. Specs first

A new feature starts as a spec in the format of GitHub Spec Kit (`github/spec-kit`, release
`v1.4.6`, commit `644715075d99`), trimmed to what is used here. The templates are in
[`templates/spec/`](templates/spec); [`templates/README.md`](templates/README.md) maps them to
Spec Kit's flow.

| File | Says | When |
|---|---|---|
| `spec.md` | What and why: user stories with acceptance scenarios, requirements, success criteria. No technology | Every `feat` |
| `plan.md` | How: technical context, the standard check, data model, files touched, risks | When there is a technical choice to make, or a change to data, security or deploy |
| `tasks.md` | The ordered tasks, by user story, each one small enough for one commit | When the work takes more than one pull request or session, and always when an agent writes it |

`fix`, `refactor`, `chore`, `docs` and dependency updates need no spec. An open question in a spec
is written `[NEEDS CLARIFICATION: ...]` and answered before the code starts.

## 6. Tests

Tests protect behaviour and business rules, and each test is named after the rule it protects.

- **Name:** the rule, as a sentence
  (`test_withdrawal_above_the_daily_limit_is_refused`, `it("refuses a withdrawal above the daily limit")`).
  A reader of the test list should read the product's rules.
- **What:** domain rules in pure functions; the boundaries where rules are enforced (server
  actions, API handlers, database policies and functions, tested against a real database with
  the roles that call them, including those that must be denied); contracts with external
  services, at their adapter.
- **Not tested:**
  - the interface: no component, screen, end-to-end-through-the-browser or visual tests (the
    handbook's `ui-check` audit is a design tool, not a test);
  - implementation details: private functions, call counts, the shape of internal data;
  - snapshot tests;
  - one test per bug: a fix adds or changes the test of a rule only when the bug showed that the
    rule was missing or wrong; otherwise the existing tests stay as they are.
- **Where:** Python in `tests/`, mirroring the package (`tests/test_<module>.py`); TypeScript
  next to the module (`<module>.test.ts`); database tests with the migrations
  (`supabase/tests/`). The repository's `CLAUDE.md` names the command.
- **CI** runs on every pull request: the standard's policy check, format, lint, type check, the
  tests and the build. Nothing else is a required check. A test that fails sometimes is fixed or
  deleted the same day; it is never retried until green.

## 7. Review flow

How a change is reviewed depends on who asked for it ([`CONTRIBUTING.md`](CONTRIBUTING.md),
Review, has the merge rules).

- **Bruno's session.** What Bruno asks while working with a session is implemented and merged by
  that session. A new feature's spec goes in the same pull request, as its first commit. Bruno
  sees the spec before the code only when he asks; then it goes as below.
- **Autonomous agents** (Forja's night shift on `core`, at night; the incident agent on
  `tenebris`, all day) never write a feature's code before Bruno approves its spec:
  1. The agent opens an issue `status:proposed`, `source:agent`, and a **spec pull request**
     (`docs(<scope>): [TASK-n] specify <feature>`, branch `docs/task-<n>/<scope>/spec-<slug>`)
     with `spec.md`, `plan.md` and `tasks.md`, labelled `source:agent`. It closes that issue.
  2. Bruno approves and merges it, or asks for changes, or closes it.
  3. Once merged, the agent opens the implementation issue (`status:ready`, linking the spec)
     and its **implementation pull request**, which follows the spec's tasks, is also
     `source:agent`, and also waits for Bruno.
  4. A `fix` the incident agent makes during an incident needs no spec; its pull request waits
     for Bruno like every agent pull request.

## 8. Token budget

Forja's night shift and the `tenebris` incident agent share Bruno's Claude subscription with his
own sessions. Their use is measured and limited so neither starves the other or Bruno.

- **Every run is recorded.** Agents run Claude Code with `--output-format json`; after each run
  they append one entry to the **ledger**: time, agent, host, repository, issue, session id,
  model, `usage` (input, output, cache read and cache write tokens), `total_cost_usd`,
  `num_turns`, `duration_ms`, and the outcome (done, stopped by budget, stopped by limit,
  failed). One ledger for both agents, kept by Forja on `core`; the `tenebris` agent writes to it
  over the tailnet.
- **Caps per agent**, measured in the API-equivalent cost of the ledger (`total_cost_usd`), with
  a turn limit per run (`--max-turns`):

  | Agent | Window | Daily cap | Weekly cap | Per run |
  |---|---|---|---|---|
  | Night shift (`core`) | 01:00 to 07:00 (America/Sao_Paulo) | to set | to set | to set |
  | Incident agent (`tenebris`) | All day, on incidents only | to set | to set | to set |

  The values are set in the ledger's configuration, not in this file, and start low.
- **Stop early.** Before a run, the agent reads the ledger; it does not start when its cap would
  be passed. When Claude Code reports a usage limit, the agent stops at once and does not try
  again before the reset time it reports. In both cases it leaves the work queued: the issue
  keeps its status and gets one comment saying why it stopped and when it can resume.
- **Bruno first.** Interactive sessions are never limited by the ledger. The agents run in the
  windows above so they use what Bruno does not; an incident takes only what it needs to
  diagnose and propose a fix.
- **Weekly look.** The weekly review reads the ledger (use per agent, runs stopped by budget or
  limit) and the caps are adjusted there.
