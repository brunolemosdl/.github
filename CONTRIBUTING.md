# Engineering standard

How work is done in every repository of `brunolemosdl` and `tenebris-forge`. Agents
(`forja-agent[bot]`) and people follow the same rules. The checks in
[`policy.yml`](.github/workflows/policy.yml) enforce what can be enforced. What the work looks
like (language, layout and naming, code style, README, versions, docs, specs, tests, review
flow, AI budget, cost) is in [`ENGINEERING.md`](ENGINEERING.md).

## Work starts from an issue

Every change has an issue in its repository. The issue number is the task id:
`TASK-123` in commits, `task-123` in branch names. Open issues with the forms of this
repository (feature, bug, chore); they ask for context, goal, acceptance criteria, the
area touched, risk and source.

| Label | Meaning |
|---|---|
| `status:proposed` | Found by the agent; waits for the owner to release it |
| `status:ready` | Released: may be taken |
| `status:in-progress` | Someone is on it |
| `status:in-review` | A pull request is open |
| `status:blocked` | Waits on something outside |
| `status:needs-owner` | Needs a decision from the owner |
| `priority:high`, `priority:normal`, `priority:low` | Order in the queue |
| `source:owner`, `source:agent` | Who asked for it |

An issue from the owner's own request is born `status:ready`; one an agent found is born
`status:proposed`. One exception, in `brunolemosdl/forja`: *Self-repair pipeline*.

The label `security` marks a security fix or change; in Forja, undoing such a commit waits for
the owner (*Self-repair pipeline*).

## Branches

```text
<type>/<task-id>/<scope>/<short-description>
feat/task-123/auth/password-reset
```

Lowercase, English, words joined by hyphens, task id required. One issue per branch.

## Commits

```text
<type>(<scope>): [<task-id>] <short description>

<detailed description>
```

```text
feat(auth): [TASK-123] add password reset functionality

- Implement password reset endpoint.
- Validate reset token expiration.
- Add unit tests for password reset flow.
```

This format is checked on the pull request title, which becomes the commit on the base branch
(pull requests merge by squash). The commits of a work branch are scratch history: their
headers are free, merges of the base branch are fine; only their author and the absence of a
tool trailer are checked.

- Conventional Commits with the scope required and the task id whenever there is an issue.
- The short description is English, imperative, lowercase, without a final period.
- A simple change is that one line. A complex one adds a blank line and one hyphen line per
  change made.
- The author is the owner. No co-author, no tool trailer, no trace of AI tooling. The other
  author accepted is the merge App (`forja-merge[bot]`), only on the merge of the base into the
  branch, and, in `brunolemosdl/forja` alone, the Apps of the *Self-repair pipeline*.

| Type | For |
|---|---|
| `feat` | New functionality |
| `fix` | Bug fix |
| `refactor` | Code change that keeps behaviour |
| `docs` | Documentation |
| `style` | Formatting |
| `test` | Tests |
| `perf` | Performance |
| `build` | Build and dependencies |
| `ci` | Continuous integration and delivery |
| `chore` | General maintenance |
| `revert` | Reverting changes |

## Pull requests

The title is the commit header. The body follows the template and starts with
`Closes #<issue>`. When the pull request mirrors an issue of another repository of the
organisation, the issue of record is named by `Closes brunolemosdl/<repo>#<issue>`, alone or on
the line right after the local `Closes #<issue>`; only these leading `Closes` lines count, and the
branch's `task-<n>` must match one of them (`Refs` in Forja's *Self-repair pipeline*). Before
opening it, the author runs the fast local checks
([`ENGINEERING.md`](ENGINEERING.md), section 8) and writes its `## Self-check`; the review its
risk tier asks for follows, in the order of *Review*, and the author answers every finding in at
most two fix loops. A new feature carries its spec (`docs/specs/`,
[`ENGINEERING.md`](ENGINEERING.md), section 7). There is no changelog file: the title is the line
the notes of the next version carry (*Versions*).

**One task, one branch, one pull request**; for a domain, one wave per pull request (*Domain
waves*). A pull request is fixed in place, never closed and opened again:

| Problem | Fix, on the same pull request |
|---|---|
| Title or body wrong | `gh pr edit`; only the policy check runs again |
| A check fails (`needs-fix`) | New commits on the branch, the delta review of the fix (*Review*), then label `ready` again |
| The base moved or conflicts | `gh pr update-branch <n>`, or merge the base locally, resolve and push |
| A commit's author or a tool trailer rejected | Amend, then `git push --force-with-lease --force-if-includes` |

Force-push is allowed only with a lease and only on the author's own unmerged branch; never on
the default branch, `staging`, a release branch, or a branch someone else pushed to. A pull
request is closed only when its task is dropped, with a one-line reason.

**Merging.** Merges happen only through the repository's merge workflow, at the commit CI tested;
GitHub's native auto-merge stays off. After the push, the pull request gets the review its risk
tier asks for (*Review*), and only then is it labelled `ready`, since `ready` is what lets it
merge; the session then ends its turn: it does not wait for CI. The workflow (Forja's
`.github/workflows/merge.yml` and `scripts/merge.py`, the model for every repository) merges by
squash, with the title and the number as subject and the hyphen lines of *What* as body, when every
check on the head commit is green and the pull request carries `ready`, or, for `source:agent`,
the owner's approving review of that commit. It never merges a draft, and never while the base
branch's own CI is red, except a pull request labelled `revert` (the revert of what broke it) or
`fix-main` (its fix), unless *Red base branch* lets more through. A failed check or a conflict
turns `ready` into `needs-fix`: whoever next works on that branch fixes it and labels `ready`
again.

There is no merge queue (not offered on these plans) and branches need not be up to date to
merge, so the order is **first green, first merged**. The base branch runs every suite after each
merge, a newer merge cancelling the older run so a burst is tested once; green moves the tag
`last-known-green`, which is what deploys, and red opens a `type:fix` issue naming the commit to
revert.

Where the repository has the covered check (ADR-94, section 2; Forja's forja#1974) and the
release step with its deploy proof (forja#1970, forja#1971), the merge changes as follows; until
then the paragraph above holds. The workflow merges only a tree a pull request run already
tested: when the base moved and the delta reaches what that run covered, it updates the branch
instead and keeps `ready`. The merge runs no test: the release tag moves to the squash commit
and the deploy follows within minutes (ADR-94, section 6). The deploy checks a proof for every
commit in `deployed..release` and fails closed: a full-suite green on it or on a descendant no
newer than `release`, `forja/covered`, or `forja/break-glass`. The base branch then runs every
suite after the merges, once for every merge since the last full run, and nightly when none
passed in the previous 12 hours; these runs sit off the path of any merge and gate only
`last-known-green` and the red-base rule.

Where the repository runs a revert routine (Forja's `infra/runner/revert.py`, on its own server
with the App's key, never in GitHub's secrets), the revert pull request opens by itself,
labelled `revert` and `ready`, and merges once green. That routine is code, not an agent (no
model, it only reverts the commit CI named), so its pull requests carry no `source:agent` and
wait for no approval.

**Red base branch** (ADR-94, section 3). Where the merge workflow implements the table below
(Forja's forja#2023, which also brings the tier and domain computation: `scripts/risk-tier.py`
and `core/domains.toml` exist only there); until then, and in repositories without a domain map,
only `revert` and `fix-main` merge while the base is red. Red is the newest finished full run of
the base branch failed on a test that fails again when replayed; a failure that names no failing
test is re-run once first and is not red. Red ends when a later full run is green; a run in
progress holds nothing. While red:

| Pull request | Merges? |
|---|---|
| `revert` or `fix-main` | Yes, always |
| Tier 0 | Yes |
| Tier 1 whose domains and selected tests do not meet the failing tests' domains | Yes |
| Tier 1 that meets them | Held |
| Tier 2 | Held |
| Anything but `revert` and `fix-main`, once red lasts 2 hours | Held; the merge pass comments once on the culprit issue so the orchestrator acts |

Red freezes `last-known-green` but not the release tag: what the table lets through deploys
forward as usual, unless the range still holds a commit without a proof.

**CI by label.** Where the repository has the merge workflow, an intermediate push runs only the
light jobs (change detection, docs and the policy). The heavy jobs (tests, builds) run when the pull
request carries `ready` (or `source:agent`), and always on the base branch. Once the label `test`
exists (Forja's forja#2026; it is not in `labels.json` yet), they also run with `test`, which the
author sets itself after its `## Self-check`, so the heavy jobs run beside the review (ADR-94,
section 4); only `ready` merges. A job `full` closes a run, and the merge workflow merges only on
its success, so a skipped job never passes for a green one. The policy also runs before every push,
from the repository's `pre-push` hook (`scripts/policy.py --local` of this repository), so it does
not fail in CI first. A failed check turns into a comment on the pull request with the tail of the
failing log and the label `needs-fix`: a new, cheap agent fixes it from the brief and that comment,
instead of resuming the long session that wrote the change.

A repository without the merge workflow yet: the session waits with one background command per
push and merges by hand at the tested commit:

```bash
sleep 30; timeout 900 gh pr checks <n> --watch --fail-fast --interval 60 >/dev/null 2>&1; echo "exit=$?"; gh pr checks <n>
gh pr merge <n> --squash --match-head-commit <sha> --subject "<title> (#<n>)" --body-file <lines>
```

No `until`, `while` or `sleep` polling loops, no second watch on the same pull request, and every
background command stopped before the session ends.

## Domain waves

Decided in ADR-94 (`docs/adr/0094-domain-waves-and-a-merge-that-trusts-the-tested-tree.md` of
`brunolemosdl/forja`, accepted by the owner on 2026-12-15). Where a repository has a domain map
(Forja's `core/domains.toml`), the work is a few large pull requests, each solving as much as it
can of one domain, instead of one small pull request per task.

- **A wave** is one goal in one domain: its folders, its spec, its card and its app
  screens.
- **The epic issue** holds the brief at the wave's level (`Owns` may name the domain's folders)
  and a `## Wave` checklist, one line per sub-task:
  `- [ ] <what>: <done when> (Owns: <files>; tier <t>)`. Sub-tasks are lines, not issues. The
  pull request says `Closes #<epic>` and copies the checklist ticked in its `## Wave` section.
- **Limits.** At most 12 checklist items; about 3,000 changed lines outside tests, generated
  files and lockfiles; 100 files; one domain plus its docs; built within one working day. What
  does not fit is the next wave. The limits in force are printed by
  `scripts/flow-metrics.py --limits`, which reads the last 10 merges into the base branch: with
  2 or more of them reverted or rolled back by the deploy, or 2 or more red-base episodes begun
  in them, the limits fall to 1,500 lines, 50 files and 8 items, and rise again once 10 merges in
  a row show at most 1. The `## Self-check` prints the limits it was measured against.
- **One commit per checklist item**, self-contained, whose own tests pass at that commit. The
  lead keeps the series linear: a helper's work lands as its item's commit, rebased or
  cherry-picked onto the wave's branch, never merged. The squash still makes one commit on the
  base branch.
- **A team inside one branch.** A lead (`architect` when the design is open, `builder` otherwise)
  makes the branch and its worktree and owns the domain's shared files (its `__init__.py` and
  `api.py`, the registries' entries, the spec, the card). Up to two helpers, so at most 3
  working agents (*Agents*), each in its own worktree on a local branch cut from the wave's branch,
  with a sub-brief that names `Epic: #<n>` and owns the files of its checklist lines (at most 10,
  disjoint from every other running agent's). While helpers run, the lead's registered `Owns` is
  only the shared files (the nested rule of the scope gate). Helpers commit and end: they never push
  or open a pull request; the gate enforces that and the 10-file limit only from forja#2022
  (`brunolemosdl/claude-config`#21), until then by the brief. The lead rebases or cherry-picks each
  helper's commit, resolves, runs the self-check and pushes. Two sub-tasks that need one file go to
  the same helper, or one after the other.
- **What still gets its own small pull request**, merged before the wave that needs it: every tier 2
  path; anything in the shared set of ADR-94, section 1 (the platform code, test fixtures and
  `conftest.py`, lockfiles, the Dockerfile, migrations, `infra/postgres/`, `metrics/`,
  `.github/workflows/`, `scripts/merge.py` and the test-selection scripts), whose change runs the
  whole suite in its pull request; a change in another domain; and a docs-only or copy fix, which
  stays tier 0. A migration goes first as an *expand* pull request; the *contract* that drops,
  renames or narrows comes after no deployed code reads it, and one that drops or rewrites data
  needs the owner's yes for that exact action before it merges. A wave that cannot be split from a
  tier 2 change is tier 2 as a whole.

## Agents

Work is delegated to role agents, decided by the owner on 2026-12-03 (#38). Their definitions
live in `brunolemosdl/claude-config` (`agents/`), linked into every machine's `~/.claude/agents`.

| Role | Model | For |
|---|---|---|
| `brief` | Haiku | Turns a problem into a brief written in the issue |
| `builder` | Sonnet | Implements one brief, in its own worktree |
| `mechanic` | Haiku | Mechanical changes: renames, docs, triage, fixing a failed check |
| `architect` | Opus | Plans, designs and hard tasks |
| `reviewer` | Sonnet | Reviews a tier 1 diff from the diff and the brief only |
| `reviewer-high` | Opus | Reviews a tier 2 diff with the security checklist |

**The brief.** Every task has one brief, written once in its issue (the `brief` issue form, or a
comment) and passed whole as the agent's prompt; the agent reads it instead of the repository's
documents:

```markdown
Issue: brunolemosdl/<repo>#<n>
Symptom and evidence: what happens, with the log, command output or numbers and their source
Goal: what will be true when this is done
Owns: the paths the agent may change, in backticks, one per line (at most 10 files)
Out of scope: what it must not touch or decide
Done when: checkable statements
Risk tier: 0, 1 or 2
Test command: the one command that proves it
Size: S, M or L (split an L)
```

**Limits.** At most 3 working agents at once, and 1 reviewer at once, or up to 3 for the per-commit
pass of a wave (*Review*); one worktree each, nesting depth 2. A scope gate (a hook of
`claude-config`) refuses an agent whose prompt lacks Issue, Goal, Owns, Out of scope, Done when or
Risk tier, whose `Owns` overlaps a running agent's, or that would be the 4th working agent. The main
session orchestrates: it opens issues and briefs, starts agents, reads their reports, and starts a
new session per theme.

**Review by risk tier**, set by the changed paths (an agent may raise the tier, never lower it):

| Tier | Paths | Review |
|---|---|---|
| 0 | Docs, tests, copy | The checks only |
| 1 | Ordinary code | A `reviewer` (Sonnet) |
| 2 | Gateway, policy, grants, migrations, money, secrets, infrastructure, CI, agent permissions, other people's messages | A `reviewer-high` (Opus) with the security checklist |

A pull request has one review, by the tier of its riskiest path; how it runs is in *Review*.

No agent waits for CI: it pushes and ends. A working agent labels `ready` itself only at tier
0; at tiers 1 and 2 the orchestrator labels it once the tier's reviewer approves.

## Forja

Policy specific to `brunolemosdl/forja`, kept here so its `CLAUDE.md` holds only what a coding
agent needs:

- **Scope.** Until Forja's v1 the software has priority, and the dissertation starts after it
  (owner, 2026-11-25). v1 is the whole plan, phases 0 to 7; the defence is still due by
  2027-03-01, revisited on 2026-12-14. The agent builds and reviews its own work; the owner
  decides. No component, phase or tool outside the plan: a new idea goes to the monthly radar
  (architecture, section 23) and enters only through a decision record.
- **The night shift** (`infra/claude`, 00:00 to 07:00) opens pull requests with `source:agent`
  that wait for the owner's approval, and asks for it only when a pull request is whole (every
  check green, safe to deploy, no conflict). Once a morning it rebases its ready pull requests on
  `main` in the order that avoids conflicts and sends him one message (WhatsApp, through the
  agents' questions of forja#546) listing them in that order.
- **Worktrees.** Each session works in its own worktree (`~/workspace/forja-<subject>`), since
  other sessions use the main checkout. It removes its worktree without asking once the pull
  request is merged, it is clean and no process uses it (`git worktree remove`, never `--force`),
  and says so in one line (owner, 2026-12-03); any other worktree needs his yes.
- **Cards and versions.** The pull request updates the card of the domain it changes (current
  state only, [`ENGINEERING.md`](ENGINEERING.md), section 6) and the feature's spec. Forja has no
  changelog file; its versions follow the deploy (ADR-100, *Versions*).
- **Session end.** Tell the owner, in 3 to 5 lines, what he should record or decide.

### Self-repair pipeline

Decided in ADR-121 (`docs/adr/0121-forja-repairs-itself-in-three-stages.md` of
`brunolemosdl/forja`, accepted by the owner on 2026-12-23, forja#2747): Forja repairs its own
failures without the owner. It holds in that repository alone, and accepting it turned nothing
on: each stage starts when the owner turns its flag on with his passkey.

- **Issues.** What starts without `status:ready` goes by stage (ADR-121, item 1): repairs of a
  failure the back end holds its own record of; then also what the owner asked in his own words;
  then also Forja's own ideas. A label, a title or a sentence in an issue proves nothing.
- **Merges.** A pull request of the pipeline merges with no approving review of the owner, on the
  verdict of an independent reviewer and the merge script's checks, unless it is on the critical
  list or changes a dependency or a screen that must wait (items 2 to 4). Those wait for him.
- **Authors.** The policy check accepts, besides the owner: every commit of `forja-builder[bot]`
  in a pull request that App opened; and `forja-agent[bot]` only on the merge of the base into a
  branch (`forja-merge[bot]` keeps that right until the merge timer replaces it).
- **`Refs`.** A pull request opened by `forja-builder[bot]`, or by `forja-agent[bot]` on a
  `revert/` branch, may start with `Refs #<issue>` instead of `Closes`, matching the branch's
  `task-<n>`: only the proof that the failure is gone closes its issue (item 6).
- **Exemptions.** A pull request those two Apps open is checked even on a `renovate/` or
  `dependabot/` branch.

## Web pages

Titles, descriptions, link previews, manifests and search rules follow
[`METADATA.md`](METADATA.md), in company products and personal apps alike. Run
`scripts/metadata.py` on the pages a pull request changes.

## Review

Until each project's `v1.0.0` (owner, 2026-12-02), the owner reviews only the pull requests
that an **autonomous agent** opens: an agent that runs on a timer or on an incident with no
person in the session (Forja's night shift on `core`; the incident agent of `tenebris`, which
runs since 2026-12-02). Its pull requests carry the label `source:agent` and wait for the
owner's approval before they merge; for a feature, the spec pull request is approved before
any code ([`ENGINEERING.md`](ENGINEERING.md), section 9). One exception, in
`brunolemosdl/forja`: *Self-repair pipeline*.

Every other pull request, opened by a session working with the owner, is reviewed by that
session and merged by the merge workflow:

1. Self-check: the author fills the pull request's `## Self-check` (below).
2. Label `test`: the author sets it after its self-check; the heavy jobs start and run beside
   the review (*Pull requests*, *CI by label*). Until forja#2026 adds the label, the heavy jobs
   start with `ready`.
3. Review the diff as its risk tier asks (*Agents*): tier 0 the checks only, tier 1 a
   `reviewer` in a fresh context (the handbook's `quality-review` skill), tier 2 a
   `reviewer-high` with the security checklist (`security-audit` for login, money, admin,
   personal data, webhooks, secrets, infrastructure or dependencies). Fix what it finds, within
   the loop limit below, before merging.
4. Delta review and delta CI of the fixes.
5. Label it `ready`: the orchestrator at tiers 1 and 2 once the review approves, the author at
   tier 0. The merge workflow merges it when every check passes, at the tested commit
   (*Pull requests*). Never bypass a protection; force-push only as *Pull requests* allows.
6. Where implemented (forja#1970, forja#1971): the deploy follows the merge and the full suite
   runs after it (*Pull requests*). The next session checks the deploy and tells the owner what
   went in.

**The self-check** (ADR-94, section 5) comes first, in the pull request's `## Self-check`: each
checklist item with the commit that does it; the test command and its counts; lint and types of
the changed files; the selection of `scripts/affected-tests.py`; the size numbers and limits of
*Domain waves*; and what it did not verify. The reviewer reads the brief, the diff and that
section, not the repository's documents.

**A wave is reviewed per commit, then as a whole.** Each commit (one checklist item) goes to
its own reviewer of that commit's tier, up to three at once; each reads the brief's line for
that item, the commit's diff and the self-check. Then one integration pass, by a reviewer of the
pull request's tier, reads the whole diff for what crosses commits (names, contracts, duplicated
code, the card and the spec) without repeating the per-commit findings. Two clean
per-commit reviews do not replace the integration pass, and the reviewer checks each ticked line
against its commit.

**Findings and re-reviews.** Findings are numbered and marked *blocker*, *should* or *nit*; a
nit never causes a round. Every review ends with `Reviewed-at: <sha>`, and a re-review reads only
the delta, `git diff <Reviewed-at>..<head>`, and the open findings.

**At most two fix loops.** The agent that wrote the code fixes at most twice. After its second
fix, what is still open goes to a fresh agent from the review comment, or to the owner when it
is a disagreement about the design.

What still waits for the owner is a decision, not a review: deleting data, spending money,
messages to other people, changing what an ADR says, and releasing an app to production
(when to launch).

`CODEOWNERS` names the owner on the sensitive paths, so GitHub shows who owns them; no
ruleset requires an approval. Always owned: `.github/`, `CODEOWNERS`, `CLAUDE.md`,
`REVIEW.md`, dependency manifests and lock files, deploy and infrastructure files.
`REVIEW.md` in each repository says, in a few lines, what failure looks like there.

## Secrets

Every server keeps its secrets one way, in [`SECRETS.md`](SECRETS.md): SOPS files in the
repository that deploys them, set with `secret` at a hidden prompt, decrypted only by the
deploy. Never a secret in a commit, a log, an issue, a pull request or a chat.

## Versions

Decided by the owner on 2026-12-17 and 2026-12-18 (forja#2128; Forja's ADR-100). A repository
that deploys publishes a version after each **successful deploy**, never at the merge: a merge
that never reaches production publishes nothing, and a rolled-back deploy writes no success, so
it publishes nothing either.

- **The trigger** is the repository's own signal of a deploy that succeeded (Forja: the commit
  status `forja/deployed` turning `success`, written by its pull deploy after the smoke check and
  the watch, only by its App). Its caller workflow passes the deployed commit to the reusable
  [`version.yml`](.github/workflows/version.yml), which runs
  [`scripts/version.py`](scripts/version.py) of this repository. A `workflow_dispatch` with the
  commit and `dry_run`, allowed to the owner only, is the manual way.
- **The number** is SemVer from the Conventional Commit subjects of the squash merges since the
  newest tag `vX.Y.Z` reachable from the deployed commit, on the deploying branch's first-parent
  history: `feat` minor; `fix`, `perf` and `revert` patch; breaking (`!` or a `BREAKING CHANGE:`
  line) major from `1.0.0` on and minor before it. `refactor`, `build`, `ci`, `test`, `style`,
  `docs` and `chore` publish nothing (a breaking one is still listed in the next notes).
  Renovate's titles follow the same rule, so `fix(deps)` of a runtime dependency is a patch and
  `chore(deps)` publishes nothing. One deploy that covers a burst of merges is one version.
- **The first version** is `v0.1.0`, at the first successful deploy after the repository adopts
  this; earlier history stays in Git. Versions stay `0.x` while the committed `version.toml` says
  `stable = false` (or the file is absent); the pull request that sets `stable = true` is reviewed
  with the code, and the version after its deploy is `v1.0.0`.
- **The notes** are the GitHub release: the titles by section (Added, Changed, Removed, Fixed,
  Security), each with its pull request number, and the compare link from the last version. No
  `CHANGELOG.md` is committed.
- **Safe by construction.** One run at a time per repository, and a running publication is never
  cancelled. GitHub keeps one pending run per group, so a newer deploy's run replaces an older
  pending one, which loses nothing: its version covers every commit since the last tag. A dry
  run has its own group and never replaces a pending publication. A commit a version tag already
  holds, or one off the deploying branch's first-parent history, publishes nothing; the token is the job's own `GITHUB_TOKEN` with `contents: write`, no App key and no
  secret. Tags `v*` are never moved or deleted: the ruleset `versions`, added by
  [`scripts/apply.py`](scripts/apply.py) to each repository with `"versions": "deploy"` in
  [`repos.json`](repos.json).

A repository that deploys nothing (research, this standard, the configuration repositories)
publishes no versions and keeps no changelog.

## Apps: staging and releases

Repositories with the `app` profile in [`repos.json`](repos.json) (the Tenebris Forge
products) keep the `staging` branch of the Tenebris Forge handbook (`quality/release.md`):

- Work branches start from `staging` and their pull requests target `staging` (squash);
  `staging` deploys to the staging environment by itself.
- `main` takes pull requests only from `staging`, or from a `fix/` branch for a hotfix, which
  is merged back into `staging` afterwards. The policy check enforces this when the caller
  passes `release_flow: true`.
- **Versions follow the production deploy** (*Versions*; the owner, 2026-12-17, forja#2128 Q7):
  the version workflow runs on the app's signal of a successful production deploy, with
  `branch` set to the branch production deploys from. `v1.0.0` is the launch, declared by the
  owner through `version.toml`. Until the app's own pull request moves it there (forja#2128, T6),
  its release pull requests (`chore(release): vX.Y.Z`, `scripts/release.sh`) and its
  `CHANGELOG.md` stay as the handbook describes.

## Exceptions

- Renovate's branches and commits (no issue behind them).
- Repositories with the `vault` profile in [`repos.json`](repos.json) have no issues and no
  pull requests; their commits follow the format above without a task id.
