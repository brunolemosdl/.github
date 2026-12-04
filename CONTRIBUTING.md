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

This format is checked on the pull request title, which becomes the commit on the base branch
(pull requests merge by squash). The commits of a work branch are scratch history: their
headers are free, merges of the base branch are fine; only their author and the absence of a
tool trailer are checked.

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
`Closes #<issue>`. Before opening it, the author runs the fast local checks
([`ENGINEERING.md`](ENGINEERING.md), section 8) and a review of the diff in a fresh context
(correctness and security) and answers every finding; after three rounds without converging,
the author stops and asks the owner. A new feature carries its spec (`docs/specs/`,
[`ENGINEERING.md`](ENGINEERING.md), section 7). A pull request does not edit `CHANGELOG.md`: the
release writes it from the merged titles (section 5).

**One task, one branch, one pull request.** A pull request is fixed in place, never closed and
opened again:

| Problem | Fix, on the same pull request |
|---|---|
| Title or body wrong | `gh pr edit`; only the policy check runs again |
| A check fails (`needs-fix`) | New commits on the branch, then label `ready` again |
| The base moved or conflicts | `gh pr update-branch <n>`, or merge the base locally, resolve and push |
| A commit's author or a tool trailer rejected | Amend, then `git push --force-with-lease --force-if-includes` |

Force-push is allowed only with a lease and only on the author's own unmerged branch; never on
the default branch, `staging`, a release branch, or a branch someone else pushed to. A pull
request is closed only when its task is dropped, with a one-line reason.

**Merging.** Merges happen only through the repository's merge workflow, at the commit CI tested;
GitHub's native auto-merge stays off. After the push, the session reviews its pull request, labels
it `ready` and ends its turn: it does not wait for CI. The workflow (Forja's
`.github/workflows/merge.yml` and `scripts/merge.py`, the model for every repository) merges by
squash, with the title and the number as subject and the hyphen lines of *What* as body, when every
check on the head commit is green and the pull request carries `ready`, or, for `source:agent`,
the owner's approving review of that commit. It never merges a draft, and never while the base
branch's own CI is red, except a pull request labelled `revert` (the revert of what broke it) or
`fix-main` (its fix). A failed check or a conflict
turns `ready` into `needs-fix`: whoever next works on that branch fixes it and labels `ready`
again.

There is no merge queue (not offered on these plans) and branches need not be up to date to
merge, so the order is **first green, first merged**. The base branch runs every suite after each
merge, a newer merge cancelling the older run so a burst is tested once; green moves the tag
`last-known-green`, which is what deploys, and red opens a `type:fix` issue naming the commit to
revert. Where the repository runs a revert routine (Forja's `infra/runner/revert.py`, on its own
server with the App's key, never in GitHub's secrets), the revert pull request opens by itself,
labelled `revert` and `ready`, and merges once green. That routine is code, not an agent (no model,
it only reverts the commit CI named), so its pull requests carry no `source:agent` and wait for no
approval.

A repository without the merge workflow yet: the session waits with one background command per
push and merges by hand at the tested commit:

```bash
sleep 30; timeout 900 gh pr checks <n> --watch --fail-fast --interval 60 >/dev/null 2>&1; echo "exit=$?"; gh pr checks <n>
gh pr merge <n> --squash --match-head-commit <sha> --subject "<title> (#<n>)" --body-file <lines>
```

No `until`, `while` or `sleep` polling loops, no second watch on the same pull request, and every
background command stopped before the session ends.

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
session and merged by the merge workflow:

1. Review the diff as a senior engineer would (the handbook's `quality-review` skill), and
   add `security-audit` for anything touching login, money, admin, personal data, webhooks,
   secrets, infrastructure or dependencies. Fix what it finds before merging.
2. Label it `ready`: the merge workflow merges it when every check passes, at the tested
   commit (*Pull requests*). Never bypass a protection; force-push only as *Pull requests*
   allows.
3. After the merge, the next session checks the deploy and tells the owner what went in.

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
