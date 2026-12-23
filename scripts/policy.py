#!/usr/bin/env python3
"""The engineering standard's check for a pull request (CONTRIBUTING.md).

Run by the reusable workflow `.github/workflows/policy.yml` inside the checked-out
repository, with the pull request event in GITHUB_EVENT_PATH. Prints every problem
found and exits 1 if there is any. Standard library only.

It also keeps decided ADRs immutable (ENGINEERING.md, section 6): a file `docs/adr/<NNNN>-<slug>.md`
whose status at the merge base is anything but Proposed or Draft may change only its Status and
Superseded by lines, may not go back to Proposed or Draft, and is never deleted or renamed. A change
of what it says is a new ADR that supersedes it.

In `brunolemosdl/forja` alone it also accepts what the self-repair pipeline writes (ADR-121 there,
*Who may author what*): see `commit_authors` and `may_refer`. The repository and the pull request's
opener come from GitHub; a commit's author is a text its writer chooses, so this keeps order and is
no proof of identity.

`policy.py --local [--base <ref>]` runs the same check before a push, from the work branch:
the branch name, its commits and the lines it adds against `origin/main` (or `--base`), and,
when the branch already has a pull request (`gh pr view`, skipped when `gh` is missing or
offline), its title and body. A repository's pre-push hook calls it, so the check never fails
in CI first.
"""

from __future__ import annotations

import difflib
import json
import os
import re
import subprocess
import sys

TYPES = "feat|fix|refactor|docs|style|test|perf|build|ci|chore|revert"
BRANCH = re.compile(rf"^({TYPES})/task-(\d+)/[a-z0-9]+(-[a-z0-9]+)*/[a-z0-9]+(-[a-z0-9]+)*$")
HEADER = re.compile(rf"^({TYPES})\(([a-z0-9]+(?:[-./][a-z0-9]+)*)\)!?: \[TASK-(\d+)\] ([a-z0-9].*)$")
TRAILER = re.compile(r"^(co-authored-by|signed-off-by|generated-by|reviewed-by|assisted-by)\s*:", re.I)
# tool signatures, not mentions: a commit may well talk about Claude Code or Copilot
TOOLING = re.compile(r"(generated|written|created) (with|by) (claude|copilot|chatgpt|an? ai)|\U0001F916", re.I)
# `Closes #22` (this repository) or `Closes <owner>/<repo>#2022` (the issue of record, when this
# pull request mirrors an issue of another repository); the owner is checked by `check_closes`.
CLOSES = re.compile(r"\b(?:closes|fixes|resolves)[ \t]+(?:([\w.-]+)/([\w.-]+))?#(\d+)\b", re.I | re.A)
CLOSES_FIRST = re.compile(r"(?:closes|fixes|resolves)[ \t]+(?:[\w.-]+/[\w.-]+)?#\d+\b", re.I | re.A)
CLOSES_OWNER = "brunolemosdl"
ORIGIN = re.compile(r"(?:git@github\.com:|ssh://git@github\.com/|https://github\.com/)([\w.-]+/[\w.-]+?)(?:\.git)?/?")
REFS_LINE = re.compile(r"refs[ \t]+#(\d+)", re.I | re.A)
SECRETS = [
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("AWS key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}")),
    ("Anthropic key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("OpenAI key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}")),
    ("Slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
]
# Apps (release flow, handbook `quality/release.md`): the release commit and the pull requests
# that prepare, promote and merge back a release carry a version, not a task.
RELEASE = re.compile(r"^chore\(release\): v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
BACK_MERGE = re.compile(r"^chore\(release\): merge v\d+\.\d+\.\d+ back into staging$")
RELEASE_BRANCH = re.compile(r"^release/v\d+\.\d+\.\d+$")
EXEMPT_BRANCHES = ("renovate/", "dependabot/")
EXEMPT_AUTHORS = ("renovate[bot]", "dependabot[bot]")
# Apps allowed to author the merge of the base into a work branch (`PUT /pulls/<n>/update-branch`
# made with the App's token). Only that merge passes for them, see `check_commit`.
MERGE_APPS = ("forja-merge[bot]",)
# The self-repair pipeline (ADR-121 of brunolemosdl/forja), in that repository only.
PIPELINE_REPO = "brunolemosdl/forja"
BUILDER_APP = "forja-builder[bot]"  # writes the commits of the pull requests it opened
AGENT_APP = "forja-agent[bot]"  # merges the base into a branch, and opens the reverts
MAX_HEADER = 100
ADR_PATH = re.compile(r"(?:^|/)docs/adr/\d{4}-[^/]+\.md$")
ADR_FIELD = re.compile(r"^\s*(?:\|\s*|[-*]\s+)?(?:\*\*)?(status|superseded by)(?:\*\*)?\s*(?:\||:)\s*(.*)$", re.I)
OPEN_STATUS = re.compile(r"^(?:proposed|draft)\b", re.I)


def commit_authors(repo: str, opener: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Who may author a commit besides the owner, for a pull request of `repo` opened by `opener`:
    the Apps whose every commit passes, and the Apps whose merge of the base passes."""
    if repo != PIPELINE_REPO:
        return (), MERGE_APPS
    return ((BUILDER_APP,) if opener == BUILDER_APP else ()), (*MERGE_APPS, AGENT_APP)


def may_refer(repo: str, opener: str, branch: str) -> bool:
    """Whether the body may start with `Refs`, which leaves the issue open until the fix is proved:
    a pull request of the pipeline, or of the revert routine on its own branch."""
    return repo == PIPELINE_REPO and (opener == BUILDER_APP or (opener == AGENT_APP and branch.startswith("revert/")))


def check_refs(lines: list[str], task: str | None) -> list[str]:
    """The `Refs #<n>` lines at the top of a body that starts with one: the branch's task is among them."""
    numbers = []
    for line in lines:
        m = REFS_LINE.fullmatch(line)
        if not m:
            break
        numbers.append(m[1])
    if task in numbers:
        return []
    named = ", ".join(f"#{n}" for n in numbers)
    return [f"body: refers to {named} but the branch " + (f"is task-{task}" if task else "names no task")]


def check_closes(body: str, task: str | None, refs: bool = False) -> list[str]:
    """The body starts with `Closes` lines, and the branch's task is among the issues they close.

    The task may be a local `#n` or a `brunolemosdl/<repo>#n` reference, so a pull request that
    mirrors an issue of another repository of the organisation can name the issue of record.
    With `refs` (see `may_refer`), a body may start with `Refs #<n>` lines instead.
    """
    lines = [line.strip() for line in body.lstrip().splitlines()]
    if refs and lines and REFS_LINE.fullmatch(lines[0]):
        return check_refs(lines, task)
    # only the run of `Closes` lines at the top counts: prose, quotes, comments and code blocks below it do not
    block = []
    for line in lines:
        if not CLOSES_FIRST.match(line):
            break
        block.append(line)
    if not block:
        return ["body: start with `Closes #<issue>` or `Closes brunolemosdl/<repo>#<issue>`"]
    errs, numbers = [], []
    for owner, repo, n in CLOSES.findall("\n".join(block)):
        if owner and owner.lower() != CLOSES_OWNER:
            errs.append(f"body: closes {owner}/{repo}#{n}, only {CLOSES_OWNER} repositories may be named")
        else:
            numbers.append((f"{owner}/{repo}" if owner else "") + f"#{n}")
    if not errs and task and not any(r.rsplit("#", 1)[1] == task for r in numbers):
        errs.append(f"body: closes {', '.join(numbers)} but the branch is task-{task}")
    return errs


def check_header(text: str, where: str, task: str | None) -> list[str]:
    m = HEADER.match(text)
    if not m:
        return [f"{where}: '{text}' is not `<type>(<scope>): [TASK-n] <short description>`"]
    errs = []
    if task and m[3] != task:
        errs.append(f"{where}: task TASK-{m[3]} differs from the branch's task-{task}")
    if text.endswith("."):
        errs.append(f"{where}: no final period")
    if len(text) > MAX_HEADER:
        errs.append(f"{where}: header longer than {MAX_HEADER} characters")
    return errs


def check_message(sha: str, message: str, author: str, owner: str, task: str | None) -> list[str]:
    where = f"commit {sha[:7]}"
    lines = message.rstrip("\n").split("\n")
    errs = [] if RELEASE.match(lines[0]) else check_header(lines[0], where, task)
    if owner and author != owner:
        errs.append(f"{where}: author is '{author}', expected '{owner}'")
    if len(lines) > 1:
        if lines[1].strip():
            errs.append(f"{where}: a blank line must separate the header from the description")
        for ln in lines[2:]:
            if ln.strip() and not ln.startswith(("- ", "  ")):
                errs.append(f"{where}: description lines start with '- ' (got '{ln[:40]}')")
                break
    for ln in lines[1:]:
        if TRAILER.match(ln.strip()):
            errs.append(f"{where}: trailer '{ln.strip()}' is not allowed")
        elif TOOLING.search(ln):
            errs.append(f"{where}: no trace of AI tooling ('{ln.strip()[:40]}')")
    return errs


def check_commit(
    sha: str,
    message: str,
    author: str,
    owner: str,
    parents: tuple[str, ...] = (),
    on_base=None,
    authors: tuple[str, ...] = (),
    merge_apps: tuple[str, ...] = MERGE_APPS,
) -> list[str]:
    """What a commit of a work branch must respect: the owner as author and no tool trailer.

    Its header is free: work merges by squash, so only the pull request title (checked
    separately) and the body the merging session writes reach the base branch. Other than the
    owner, the author may be an App of `merge_apps` merging the base into the branch (a commit
    with two parents whose second parent `on_base` says is on the base), or an App of `authors`
    (`commit_authors` gives both). Anything else by an App is refused. Both problems found here
    are fixed in place, with an amend and `git push --force-with-lease` on the author's own
    branch."""
    where = f"commit {sha[:7]}"
    merge_app = author in merge_apps and len(parents) == 2 and on_base is not None and on_base(parents[1])
    allowed = not owner or author == owner or author in authors or merge_app
    errs = [] if allowed else [f"{where}: author is '{author}', expected '{owner}'"]
    for ln in message.rstrip("\n").split("\n")[1:]:
        if TRAILER.match(ln.strip()):
            errs.append(f"{where}: trailer '{ln.strip()}' is not allowed")
        elif TOOLING.search(ln):
            errs.append(f"{where}: no trace of AI tooling ('{ln.strip()[:40]}')")
    return errs


def check_commits(head: str, base: str, owner: str, repo: str = "", opener: str = "") -> list[str]:
    """`check_commit` for every commit of `head` that `base` does not have."""
    def on_base(sha: str) -> bool:
        return subprocess.run(["git", "merge-base", "--is-ancestor", sha, base], capture_output=True).returncode == 0

    errs: list[str] = []
    authors, merge_apps = commit_authors(repo, opener)
    log = git("log", "--format=%H%x1f%an%x1f%P%x1f%B%x1e", head, f"^{base}")
    for rec in filter(None, (r.strip("\n") for r in log.split("\x1e"))):
        sha, author, parents, message = rec.split("\x1f", 3)
        errs += check_commit(sha, message, author, owner, tuple(parents.split()), on_base, authors, merge_apps)
    return errs


def check_added(diff: str) -> list[str]:
    errs, path = [], None
    for ln in diff.splitlines():
        if ln.startswith("+++ "):
            path = ln[6:] if ln.startswith("+++ b/") else None
            continue
        if not ln.startswith("+") or path is None:
            continue
        text = ln[1:]
        if path.endswith(".md") and "—" in text:
            errs.append(f"{path}: em dash in an added line ('{text.strip()[:50]}')")
        for name, pat in SECRETS:
            if pat.search(text):
                errs.append(f"{path}: looks like a {name} in an added line")
    return errs


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def adr_header(lines: list[str]) -> int:
    """How many lines the ADR's header block has: everything before its first `## ` section."""
    return next((i for i, line in enumerate(lines) if line.startswith("## ")), len(lines))


def adr_status(text: str) -> str | None:
    """The value of an ADR's Status field (a `| Status | ... |` row or a `Status: ...` line in its
    header block), or None."""
    lines = text.splitlines()
    for line in lines[: adr_header(lines)]:
        m = ADR_FIELD.match(line)
        if m and m[1].lower() == "status":
            return m[2].strip().strip("|").strip()
    return None


def check_adr(path: str, before: str, after: str | None) -> list[str]:
    """What a pull request may do to one ADR: anything while it is Proposed or Draft; once decided,
    change only its Status and Superseded by lines (blank lines aside), never back to an open status."""
    status = adr_status(before)
    if status is None or OPEN_STATUS.match(status):
        return []
    if after is None:
        return [f"{path}: a decided ADR ({status[:30]}) is never deleted or renamed; supersede it with a new ADR"]
    errs = []
    new_status = adr_status(after)
    if new_status is not None and OPEN_STATUS.match(new_status):
        errs.append(f"{path}: a decided ADR does not go back to '{new_status[:30]}'")
    old, new = before.splitlines(), after.splitlines()
    old_header, new_header = adr_header(old), adr_header(new)
    changed = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag != "equal":
            changed += [(i, old[i], old_header) for i in range(i1, i2)]
            changed += [(j, new[j], new_header) for j in range(j1, j2)]
    for index, line, header in changed:
        if line.strip() and not (index < header and ADR_FIELD.match(line)):
            errs.append(
                f"{path}: a decided ADR changes only the Status and Superseded by lines of its header "
                f"(got '{line.strip()[:50]}'); write a new ADR that supersedes it"
            )
            break
    return errs


def check_adrs(base: str, head: str) -> list[str]:
    """`check_adr` for every ADR that `head` modifies, deletes or renames since its merge base with `base`."""
    since = git("merge-base", base, head).strip()
    errs: list[str] = []
    for line in git("diff", "--name-status", "--no-renames", since, head).splitlines():
        change, _, path = line.partition("\t")
        if change == "A" or not ADR_PATH.search(path):
            continue
        before = git("show", f"{since}:{path}")
        after = None if change == "D" else git("show", f"{head}:{path}")
        errs += check_adr(path, before, after)
    return errs


def check_release_flow(branch: str, target: str, title: str) -> tuple[str, list[str]]:
    """Where a pull request may go in an app. Returns its kind ("work", "prepare", "promote",
    "back-merge" or "hotfix") and the problems found."""
    if target == "main":
        if branch == "staging":
            return "promote", [] if RELEASE.match(title) else [f"title: a promotion is `chore(release): vX.Y.Z` (got '{title}')"]
        if branch.startswith("fix/"):
            return "hotfix", []
        return "work", [f"pull requests into main come only from staging (or a fix/ hotfix), not '{branch}'"]
    if target == "staging":
        if branch == "main":
            return "back-merge", [] if BACK_MERGE.match(title) else [f"title: a back-merge is `chore(release): merge vX.Y.Z back into staging`"]
        if RELEASE_BRANCH.match(branch):
            return "prepare", [] if RELEASE.match(title) else [f"title: a release is `chore(release): vX.Y.Z` (got '{title}')"]
        return "work", []
    return "work", [f"pull requests go into staging (or main for a release), not '{target}'"]


def local_repo() -> str:
    """`<owner>/<name>` of `origin` when it is on GitHub, else empty (no repository's exception applies)."""
    r = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True)
    m = ORIGIN.fullmatch(r.stdout.strip()) if r.returncode == 0 else None
    return m[1] if m else ""


def local_pr(branch: str) -> dict | None:
    """The pull request of the branch, as the event would carry it, or None (none yet, no gh)."""
    try:
        r = subprocess.run(
            ["gh", "pr", "view", branch, "--json", "title,body,author"],
            capture_output=True, text=True, timeout=15,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    data = json.loads(r.stdout)
    login = (data.get("author") or {}).get("login", "")
    if login.startswith("app/"):  # `gh` writes an App as `app/<name>`, the event as `<name>[bot]`
        login = f"{login[4:]}[bot]"
    return {"title": data.get("title", ""), "body": data.get("body") or "", "login": login}


def local_main(argv: list[str]) -> int:
    """The check before a push: the same rules, from the work branch and its commits."""
    i = argv.index("--base") + 1 if "--base" in argv else 0
    base = argv[i] if 0 < i < len(argv) else "origin/main"
    owner = os.environ.get("OWNER_NAME", "Bruno Lemos")
    branch = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    if branch in ("main", "staging", "HEAD") or branch.startswith(EXEMPT_BRANCHES):
        print(f"{branch}: not a work branch, nothing to check")
        return 0
    errs: list[str] = []
    m = BRANCH.match(branch)
    task = m[2] if m else None
    if not m:
        errs.append(f"branch '{branch}' is not `<type>/task-<n>/<scope>/<short-description>`")
    pr = local_pr(branch)
    repo, opener = local_repo(), pr["login"] if pr else ""
    if pr:
        errs += check_header(pr["title"], "title", task)
        errs += check_closes(pr["body"], task, may_refer(repo, opener, branch))
    errs += check_commits("HEAD", base, owner, repo, opener)
    errs += check_added(git("diff", "--unified=0", f"{base}...HEAD"))
    errs += check_adrs(base, "HEAD")
    for e in errs:
        print(f"policy: {e}", file=sys.stderr)
    print(f"policy: {len(errs)} problem(s), fix them before the push" if errs else "policy: the branch follows the standard")
    return 1 if errs else 0


def main() -> int:
    if "--local" in sys.argv:
        return local_main(sys.argv)
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"]))
    pr = event["pull_request"]
    owner = os.environ.get("OWNER_NAME", "")
    branch, title, body = pr["head"]["ref"], pr["title"], pr.get("body") or ""
    base, head = pr["base"]["sha"], pr["head"]["sha"]
    repo = (pr["base"].get("repo") or {}).get("full_name", "")
    opener = pr["user"]["login"]
    # the pipeline's Apps do not leave the check by naming a branch like a dependency bot's
    pipeline = repo == PIPELINE_REPO and opener in (BUILDER_APP, AGENT_APP)
    if (branch.startswith(EXEMPT_BRANCHES) and not pipeline) or opener in EXEMPT_AUTHORS:
        print(f"{branch}: exempt from the standard (dependency updates)")
        return 0
    errs: list[str] = []
    if os.environ.get("RELEASE_FLOW") == "true":
        kind, errs = check_release_flow(branch, pr["base"]["ref"], title)
        if kind in ("promote", "back-merge", "prepare"):
            # promote and back-merge carry commits already checked on their way in
            if kind == "prepare":
                log = git("log", "--format=%H%x1f%an%x1f%B%x1e", f"{base}..{head}")
                for rec in filter(None, (r.strip("\n") for r in log.split("\x1e"))):
                    sha, author, message = rec.split("\x1f", 2)
                    if not RELEASE.match(message.split("\n", 1)[0]):
                        errs.append(f"commit {sha[:7]}: a release branch holds only the release commit")
                    errs += check_message(sha, message, author, owner, None)
                errs += check_added(git("diff", "--unified=0", f"{base}...{head}"))
            for e in errs:
                print(f"::error::{e}")
            print(f"{kind}: " + (f"{len(errs)} problem(s)" if errs else "follows the release flow"))
            return 1 if errs else 0
    # The branch may hold merges of a newer base ("Update branch"): measure against the base
    # branch as fetched, so the base's own commits and lines are not taken for the branch's.
    ref = f"origin/{pr['base']['ref']}"
    if subprocess.run(["git", "rev-parse", "--verify", "--quiet", ref], capture_output=True).returncode == 0:
        base = ref
    m = BRANCH.match(branch)
    task = m[2] if m else None
    if not m:
        errs.append(f"branch '{branch}' is not `<type>/task-<n>/<scope>/<short-description>`")
    errs += check_header(title, "title", task)
    errs += check_closes(body, task, may_refer(repo, opener, branch))
    errs += check_commits(head, base, owner, repo, opener)
    errs += check_added(git("diff", "--unified=0", f"{base}...{head}"))
    errs += check_adrs(base, head)
    for e in errs:
        print(f"::error::{e}")
    print(f"{len(errs)} problem(s)" if errs else "the pull request follows the standard")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
