# Engineering standard

How work is done in every repository of `brunolemosdl` and `tenebris-forge`. Agents
(`forja-agent[bot]`) and people follow the same rules. The checks in
[`policy.yml`](.github/workflows/policy.yml) enforce what can be enforced. What the work looks
like (language, layout and naming, code style, README, changelog, docs, specs, tests, review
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
`status:proposed`.

## Branches

```
<type>/<task-id>/<scope>/<short-description>
feat/task-123/auth/password-reset
```

Lowercase, English, words joined by hyphens, task id required. One issue per branch.

## Commits

```
<type>(<scope>): [<task-id>] <short description>

<detailed description>
```

```
feat(auth): [TASK-123] add password reset functionality

- Implement password reset endpoint.
- Validate reset token expiration.
- Add unit tests for password reset flow.
```

- Conventional Commits with the scope required and the task id whenever there is an issue.
- The short description is English, imperative, lowercase, without a final period.
- A simple change is that one line. A complex one adds a blank line and one `- ` line per
  change made.
- The author is the owner. No co-author, no tool trailer, no trace of AI tooling.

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
`Closes #<issue>`. Before opening it, the author runs the checks and a review of the diff
in a fresh context (correctness and security) and answers every finding; after three
rounds without converging, the author stops and asks the owner.

Pull requests merge by squash (one commit per pull request, its header in the standard format), never by auto-merge, and the branch is deleted after.
A new feature carries its spec (`docs/specs/`, [`ENGINEERING.md`](ENGINEERING.md), section 7),
and every change people notice adds its line to `CHANGELOG.md` (section 5).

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
any code ([`ENGINEERING.md`](ENGINEERING.md), section 9).

Every other pull request, opened by a session working with the owner, is reviewed by that
session and merged by it:

1. Review the diff as a senior engineer would (the handbook's `quality-review` skill), and
   add `security-audit` for anything touching login, money, admin, personal data, webhooks,
   secrets, infrastructure or dependencies. Fix what it finds before merging.
2. Merge when every required check passes, at the exact commit
   (`gh pr merge --match-head-commit <sha>`), with the repository's method. Never auto-merge,
   bypass a protection or force-push.
3. Check the deploy, then tell the owner what went in.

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

## Tags

A repository starts tagging only when its owner declares the first version done
(`v1.0.0`, annotated). From then on, semantic versions follow the merged commits.

## Apps: staging and releases

Repositories with the `app` profile in [`repos.json`](repos.json) (the Tenebris Forge
products) follow the release flow of the Tenebris Forge handbook (`quality/release.md`):

- Work branches start from `staging` and their pull requests target `staging` (squash);
  `staging` deploys to the staging environment by itself.
- A release is prepared by `scripts/release.sh` of the app: the pull request
  `chore(release): vX.Y.Z` into `staging` (version and `CHANGELOG.md`), then the promotion
  pull request `chore(release): vX.Y.Z` from `staging` into `main` (merge commit), opened when
  the owner asks for a release.
- Merging into `main` tags `vX.Y.Z` and publishes the GitHub Release; production deploys the
  tag. Versions start at `v0.1.0`; `v1.0.0` is the launch, declared by the owner.
- `main` takes pull requests only from `staging`, or from a `fix/` branch for a hotfix, which
  is merged back into `staging` after its release (`chore(release): merge vX.Y.Z back into
  staging`). The policy check enforces this when the caller passes `release_flow: true`.

## Exceptions

- Renovate's branches and commits (no issue behind them).
- Repositories with the `vault` profile in [`repos.json`](repos.json) have no issues and no
  pull requests; their commits follow the format above without a task id.
