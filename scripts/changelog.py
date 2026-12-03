#!/usr/bin/env python3
"""Writes a Keep a Changelog section from the subjects of the merged pull requests.

    python3 scripts/changelog.py [--since REF] [--version X.Y.Z] [--date YYYY-MM-DD] [--repo OWNER/NAME]

Pull requests merge by squash, so each commit of the base branch's first-parent history is one
pull request whose subject is its title (CONTRIBUTING.md). The subjects after REF (the last tag
by default, or the whole history) are grouped into sections; `docs`, `test`, `ci`, `chore`,
`style` and `build` are left out. Prints Markdown to paste under the changelog's heading; the
release pull request is its only writer (ENGINEERING.md, section 5). Standard library only.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys

SUBJECT = re.compile(
    r"^(?P<type>[a-z]+)\((?P<scope>[a-z0-9]+(?:[-./][a-z0-9]+)*)\)(?P<bang>!?): "
    r"(?:\[TASK-(?P<task>\d+)\] )?(?P<text>.+?)(?: \(#(?P<pr>\d+)\))?$"
)
SECTIONS = ("Added", "Changed", "Removed", "Fixed", "Security")
LEFT_OUT = {"docs", "test", "ci", "chore", "style", "build"}


def section(kind: str, scope: str, breaking: bool) -> str | None:
    """The Keep a Changelog section of a change, or None when people do not notice it."""
    if scope == "security" or (kind == "fix" and scope.startswith("security")):
        return "Security"
    if breaking:
        return "Changed"
    return {"feat": "Added", "fix": "Fixed", "perf": "Changed", "refactor": None, "revert": "Removed"}.get(kind)


def entries(subjects: list[str], repo: str | None) -> dict[str, list[str]]:
    """Each subject that people notice as a line, by section, in the order given."""
    out: dict[str, list[str]] = {s: [] for s in SECTIONS}
    for subject in subjects:
        m = SUBJECT.match(subject.strip())
        if not m or m["type"] in LEFT_OUT:
            continue
        where = section(m["type"], m["scope"], bool(m["bang"]))
        if not where:
            continue
        text = m["text"][0].upper() + m["text"][1:]
        links = []
        if m["task"]:
            links.append(f"[#{m['task']}](https://github.com/{repo}/issues/{m['task']})" if repo else f"#{m['task']}")
        if m["pr"] and m["pr"] != m["task"]:
            links.append(f"[#{m['pr']}](https://github.com/{repo}/pull/{m['pr']})" if repo else f"#{m['pr']}")
        out[where].append(f"- {m['scope']}: {text}" + (f" ({', '.join(links)})" if links else ""))
    return out


def render(by_section: dict[str, list[str]], version: str | None, date: str | None) -> str:
    """The Markdown section: `## [Unreleased]` or `## [X.Y.Z] - date`, then its subsections."""
    head = f"## [{version}] - {date}" if version else "## [Unreleased]"
    parts = [head]
    for name in SECTIONS:
        if by_section[name]:
            parts += ["", f"### {name}", "", *by_section[name]]
    return "\n".join(parts) + "\n"


def last_tag() -> str | None:
    """The newest tag reachable from HEAD, or None when the repository has none."""
    r = subprocess.run(["git", "describe", "--tags", "--abbrev=0"], capture_output=True, text=True)
    return r.stdout.strip() or None


def main() -> int:
    """Reads the first-parent history after `--since` and prints the section."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--since", help="tag, commit or date (YYYY-MM-DD); default: the last tag")
    ap.add_argument("--version")
    ap.add_argument("--date")
    ap.add_argument("--repo", help="OWNER/NAME, to link issues and pull requests")
    args = ap.parse_args()
    since = args.since or last_tag()
    cmd = ["git", "log", "--first-parent", "--format=%s"]
    if since and re.fullmatch(r"\d{4}-\d{2}-\d{2}", since):
        cmd.append(f"--since={since}")
    elif since:
        cmd.append(f"{since}..HEAD")
    subjects = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.splitlines()
    sys.stdout.write(render(entries(subjects, args.repo), args.version, args.date))
    return 0


if __name__ == "__main__":
    sys.exit(main())
