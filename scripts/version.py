#!/usr/bin/env python3
"""Compute and publish the next version from the Conventional Commits deployed since the last tag.

The standard's one parser of versions (CONTRIBUTING.md, Versions), run by the reusable workflow
`.github/workflows/version.yml` inside the calling repository. A pull request merges by squash, so
each commit of the release branch's first-parent history is one pull request whose subject is its
title. A successful deploy of a commit starts `publish` on that commit; the highest change since the
last tag `vX.Y.Z` decides the bump:

| Subject | Bump |
| --- | --- |
| `!` after the type or scope, or a `BREAKING CHANGE:` line in the body | major (minor while the last tag is 0.x) |
| `feat` | minor |
| `fix`, `perf`, `revert` | patch |
| any other type, or not a Conventional Commit | none: nothing is published (a breaking one is still listed in the notes) |

`version.toml` holds `stable`. While it is `false` the versions stay 0.x. Once a pull request sets it to
`true`, the next deploy publishes `v1.0.0`, whatever it carries, and the rules above apply from there.

A repository without `version.toml` is not stable either, so it stays 0.x until it adds the file.

With no tag yet the first version is `v0.1.0`, published at the first successful deploy: its notes list
what merged after the commit that added `version.toml` (nothing when the file is absent), since earlier
history is in Git. With `--repo OWNER/NAME` (default: `GITHUB_REPOSITORY`) the notes end with the
compare link from the last tag.

    version.py next [--rev REV] [--subject S]...      the next tag, or nothing when none is due
    version.py notes [--rev REV] [--subject S]... [--repo R]
                                                      the notes of that version
    version.py publish --rev SHA [--main REF] [--repo R] [--dry-run]
                                                      create the tag and the GitHub release at SHA
                                                      (40 hexadecimal characters, nothing else)

`--subject` replaces the commits after the last tag. `publish` does nothing when no version is due, when
a tag already holds SHA, or when SHA is not on the first-parent history of `--main` (default
`origin/main`); it calls `gh release create`, which needs `GH_TOKEN` with contents: write. `--dry-run`
prints what it would do and calls nothing.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

SUBJECT = re.compile(
    r"^(?P<type>[a-z]+)(?:\((?P<scope>[a-z0-9]+(?:[-./][a-z0-9]+)*)\))?(?P<bang>!?): "
    r"(?:\[TASK-(?P<task>\d+)\] )?(?P<text>.+?)(?: \(#(?P<pr>\d+)\))?$"
)
TAG = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
LOGIN = re.compile(r"(?<![\w`@/])@[A-Za-z0-9][\w-]*(?:/[\w-]+)?")
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
REPO = re.compile(r"^[A-Za-z0-9][\w.-]*/[\w.-]+$")
BREAKING = re.compile(r"^BREAKING[ -]CHANGE: ", re.M)
MINOR = frozenset({"feat"})
PATCH = frozenset({"fix", "perf", "revert"})
SECTIONS = ("Added", "Changed", "Removed", "Fixed", "Security")
VERSION_FILE = "version.toml"
NONE, PATCH_BUMP, MINOR_BUMP, MAJOR_BUMP = 0, 1, 2, 3


@dataclass(frozen=True)
class Commit:
    """One merged pull request: its subject and body."""

    subject: str
    body: str = ""


def git(*args: str, cwd: Path | None = None) -> str:
    """Run git and return its output (raises on failure)."""
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def parse_tag(tag: str) -> tuple[int, int, int]:
    """The numbers of a `vX.Y.Z` tag."""
    m = TAG.match(tag)
    if not m:
        raise ValueError(f"not a version tag: {tag!r}")
    return int(m[1]), int(m[2]), int(m[3])


def is_stable(rev: str, cwd: Path | None = None) -> bool:
    """Whether `version.toml` at `rev` says `stable = true`; a `rev` without the file is not stable."""
    try:
        text = git("show", f"{rev}:{VERSION_FILE}", cwd=cwd)
    except subprocess.CalledProcessError:
        return False
    return tomllib.loads(text).get("stable") is True


def last_tag(rev: str, cwd: Path | None = None) -> str | None:
    """The highest version tag `vX.Y.Z` reachable from `rev`, or None when there is none."""
    tags = [t for t in git("tag", "--merged", rev, "--list", "v*", cwd=cwd).split() if TAG.match(t)]
    return max(tags, key=parse_tag, default=None)


def first_version_base(rev: str, cwd: Path | None = None) -> str | None:
    """The commit that added `version.toml` on the first-parent history of `rev`, or None."""
    added = git(
        "log", "--first-parent", "--diff-filter=A", "--format=%H", rev, "--", VERSION_FILE, cwd=cwd
    ).split()
    return added[-1] if added else None


def commits_since(tag: str | None, rev: str, cwd: Path | None = None) -> list[Commit]:
    """The first-parent commits after `tag` (or after the adding of `version.toml`) up to `rev`, oldest first.

    With neither a tag nor `version.toml` there is no start, so the first version lists nothing."""
    base = tag or first_version_base(rev, cwd)
    if base is None:
        return []
    out = git("log", "--first-parent", "--reverse", "--format=%s%x1f%b%x1e", f"{base}..{rev}", cwd=cwd)
    commits = []
    for record in out.split("\x1e"):
        if not record.strip():
            continue
        subject, _, body = record.strip("\n").partition("\x1f")
        commits.append(Commit(subject.strip(), body.strip()))
    return commits


def is_breaking(commit: Commit) -> bool:
    """Whether a Conventional Commit marks itself breaking, by `!` or by a `BREAKING CHANGE:` line."""
    m = SUBJECT.match(commit.subject)
    return bool(m and (m["bang"] or BREAKING.search(commit.body)))


def bump_of(commit: Commit) -> int:
    """How much one commit moves the version: a type that ships nothing moves it by none, breaking or not."""
    m = SUBJECT.match(commit.subject)
    if not m or m["type"] not in MINOR | PATCH:
        return NONE
    if is_breaking(commit):
        return MAJOR_BUMP
    return MINOR_BUMP if m["type"] in MINOR else PATCH_BUMP


def next_version(tag: str | None, commits: Sequence[Commit], stable: bool = False) -> str | None:
    """The tag after `tag` that `commits` call for, or None when none of them ships a change.

    With no tag the first version is v0.1.0; with `stable` and a 0.x tag it is v1.0.0."""
    if tag is None:
        return "v0.1.0"
    major, minor, patch = parse_tag(tag)
    if stable and major == 0:
        return "v1.0.0"
    bump = max((bump_of(c) for c in commits), default=NONE)
    if bump == NONE:
        return None
    if bump == MAJOR_BUMP and major == 0:
        bump = MINOR_BUMP
    if bump == MAJOR_BUMP:
        return f"v{major + 1}.0.0"
    if bump == MINOR_BUMP:
        return f"v{major}.{minor + 1}.0"
    return f"v{major}.{minor}.{patch + 1}"


def section(commit: Commit) -> str | None:
    """The notes' section of a commit, or None when it ships nothing.

    A type that publishes nothing is still listed, under Changed, when it marks itself breaking."""
    m = SUBJECT.match(commit.subject)
    if not m:
        return None
    if m["type"] not in MINOR | PATCH:
        return "Changed" if is_breaking(commit) else None
    scope = m["scope"] or ""
    if scope == "security" or (m["type"] == "fix" and scope.startswith("security")):
        return "Security"
    if is_breaking(commit) or m["type"] == "perf":
        return "Changed"
    return {"feat": "Added", "fix": "Fixed", "revert": "Removed"}[m["type"]]


def plain(text: str) -> str:
    """`text` with every `@login` in backticks, so a release note never mentions anyone."""
    return LOGIN.sub(lambda m: f"`{m[0]}`", text)


def notes(
    version: str, commits: Sequence[Commit], first: bool = False, previous: str | None = None, repo: str = ""
) -> str:
    """The release notes: one line per shipped pull request, by section, then the compare link.

    The link is written only when both `previous` (the last tag) and `repo` (`OWNER/NAME`) are known."""
    by_section: dict[str, list[str]] = {s: [] for s in SECTIONS}
    for commit in commits:
        where = section(commit)
        m = SUBJECT.match(commit.subject)
        if where is None or m is None:
            continue
        text = plain(m["text"][0].upper() + m["text"][1:])
        mark = " (breaking)" if is_breaking(commit) else ""
        pr = f" (#{m['pr']})" if m["pr"] else ""
        by_section[where].append(f"- {m['scope'] or m['type']}: {text}{mark}{pr}")
    parts = [f"## {version}"]
    if first:
        parts += ["", "The first version. Earlier history is in Git."]
    for name in SECTIONS:
        if by_section[name]:
            parts += ["", f"### {name}", "", *by_section[name]]
    if previous and REPO.match(repo):
        parts += ["", f"Compare: https://github.com/{repo}/compare/{previous}...{version}"]
    return "\n".join(parts) + "\n"


def tags_holding(sha: str, cwd: Path | None = None) -> list[str]:
    """The version tags whose commit contains `sha`."""
    return [t for t in git("tag", "--contains", sha, cwd=cwd).split() if TAG.match(t)]


def on_main(sha: str, main: str, cwd: Path | None = None) -> bool:
    """Whether `sha` is on the first-parent history of `main`."""
    return sha in git("rev-list", "--first-parent", main, cwd=cwd).split()


def plan(rev: str, subjects: Sequence[str], cwd: Path | None = None) -> tuple[str | None, list[Commit], bool]:
    """The next tag for `rev`, the commits it covers and whether it is the first version."""
    tag = last_tag(rev, cwd)
    commits = [Commit(s) for s in subjects] if subjects else commits_since(tag, rev, cwd)
    return next_version(tag, commits, is_stable(rev, cwd)), commits, tag is None


def publish(sha: str, main: str, dry_run: bool, cwd: Path | None = None, repo: str = "") -> int:
    """Tag `sha` and publish its notes, unless nothing is due, a tag already holds it or it is off `main`."""
    if not FULL_SHA.match(sha):
        print(f"version: {sha!r} is not a full commit hash", file=sys.stderr)
        return 1
    if not on_main(sha, main, cwd):
        print(f"version: {sha[:12]} is not on the first-parent history of {main}, nothing to publish")
        return 0
    held = tags_holding(sha, cwd)
    if held:
        print(f"version: {sha[:12]} is already in {', '.join(sorted(held))}, nothing to publish")
        return 0
    version, commits, first = plan(sha, [], cwd)
    if version is None:
        print(f"version: nothing since the last tag ships a change, no version for {sha[:12]}")
        return 0
    if git("tag", "--list", version, cwd=cwd).strip():
        print(f"version: the tag {version} already exists and does not hold {sha[:12]}", file=sys.stderr)
        return 1
    text = notes(version, commits, first, last_tag(sha, cwd), repo)
    if dry_run:
        print(f"version: would tag {version} at {sha[:12]} and publish:\n{text}")
        return 0
    subprocess.run(
        ["gh", "release", "create", version, "--target", sha, "--title", version, "--notes-file", "-"],
        input=text,
        text=True,
        check=True,
        cwd=cwd,
    )
    print(f"version: published {version} at {sha[:12]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run one command of the module's docstring."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("next", "notes"):
        p = sub.add_parser(name)
        p.add_argument("--rev", default="HEAD")
        p.add_argument("--subject", action="append", default=[])
        p.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    pub = sub.add_parser("publish")
    pub.add_argument("--rev", required=True)
    pub.add_argument("--main", default="origin/main")
    pub.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""))
    pub.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    if args.cmd == "publish":
        if not FULL_SHA.match(args.rev):
            print(f"version: {args.rev!r} is not a full commit hash", file=sys.stderr)
            return 1
        sha = git("rev-parse", "--verify", f"{args.rev}^{{commit}}").strip()
        return publish(sha, args.main, args.dry_run, repo=args.repo)
    version, commits, first = plan(args.rev, args.subject)
    if args.cmd == "next":
        if version:
            print(version)
        return 0
    if version:
        sys.stdout.write(notes(version, commits, first, last_tag(args.rev), args.repo))
    return 0


if __name__ == "__main__":
    sys.exit(main())
