#!/usr/bin/env python3
"""Format and lint the YAML, JSON and TOML files a pull request changes (ENGINEERING.md, section 4).

Run by the job `config` of the reusable workflow `.github/workflows/policy.yml` inside the checked-out
repository. Standard library only.

    python3 scripts/lint.py --base SHA [--head SHA] [--mode report|enforce]
    python3 scripts/lint.py [--mode report|enforce] FILE...

| Files | Tool |
| --- | --- |
| `*.yaml`, `*.yml`, `*.json`, `*.jsonc` | Prettier `--check`, with the standard's `lint/prettier.json` |
| `*.toml` | Taplo `fmt --check`, with the repository's `taplo.toml` or `.taplo.toml`, else the standard's |
| `.github/workflows/*.yml` | actionlint as well, with the repository's `.github/actionlint.yaml` if any |

Prettier always runs with the standard's config, so a repository's own Prettier plugins are never
needed here, and every repository formats its config files the same way; its `.prettierignore` still
applies. Lockfiles are skipped. Only the files the pull request adds, copies, modifies or renames
are read, so a file it never touched never fails it.

`report` (the default) prints each finding as a warning and exits 0, also when a tool cannot be
installed; `enforce` prints errors and exits 1. A repository switches to `enforce` after its one-time
formatting commit. Every tool is downloaded at a pinned version and checked against its pinned
digest before it runs, whatever is on PATH: Prettier as the npm tarball from registry.npmjs.org
(its sha512 integrity, never through `npx`, so a pull request's `.npmrc` cannot redirect it), run
with `node` and with `.editorconfig` ignored; Taplo and actionlint as release binaries (SHA-256).
"""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import io
import os
import platform
import stat
import subprocess
import sys
import tarfile
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path

STANDARD = Path(__file__).resolve().parent.parent
PRETTIER = "3.10.3"
PRETTIER_SUFFIXES = (".yaml", ".yml", ".json", ".jsonc")
LOCKFILES = frozenset({"package-lock.json", "npm-shrinkwrap.json", "pnpm-lock.yaml", "composer.lock"})
TAPLO_CONFIGS = ("taplo.toml", ".taplo.toml")
WORKFLOWS = ".github/workflows/"
DOWNLOADS = {
    "prettier": (
        f"https://registry.npmjs.org/prettier/-/prettier-{PRETTIER}.tgz",
        "sha512-BTnIlluKDaNehpeqxmLdnGWzqQymkp9A7bk0oPcKBeXaTGreVa0Kc/Wmu/T1baKNCbxvDPBVCaRP4ZGCfL16QA==",
    ),
    "taplo": (
        "https://github.com/tamasfe/taplo/releases/download/0.10.0/taplo-linux-x86_64.gz",
        "8fe196b894ccf9072f98d4e1013a180306e17d244830b03986ee5e8eabeb6156",
    ),
    "actionlint": (
        "https://github.com/rhysd/actionlint/releases/download/v1.7.12/actionlint_1.7.12_linux_amd64.tar.gz",
        "8aca8db96f1b94770f1b0d72b6dddcb1ebb8123cb3712530b08cc387b349a3d8",
    ),
}
MODES = ("report", "enforce")

Runner = Callable[[Sequence[str]], "subprocess.CompletedProcess[str]"]


def changed(base: str, head: str) -> list[str]:
    """The files `head` adds, copies, modifies or renames since its merge base with `base`."""
    out = subprocess.run(
        ["git", "diff", "--name-only", "--diff-filter=ACMR", "-z", f"{base}...{head}"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [p for p in out.split("\0") if p]


def select(paths: Sequence[str]) -> dict[str, list[str]]:
    """The files each tool checks, in the order given; lockfiles and missing files are left out."""
    groups: dict[str, list[str]] = {"prettier": [], "taplo": [], "actionlint": []}
    for path in paths:
        name = Path(path).name
        if name in LOCKFILES or not Path(path).is_file():
            continue
        suffix = Path(path).suffix.lower()
        if suffix in PRETTIER_SUFFIXES:
            groups["prettier"].append(path)
        elif suffix == ".toml":
            groups["taplo"].append(path)
        if path.startswith(WORKFLOWS) and suffix in (".yml", ".yaml") and "/" not in path[len(WORKFLOWS):]:
            groups["actionlint"].append(path)
    return groups


def commands(groups: dict[str, list[str]], tools: dict[str, str], root: Path = Path(".")) -> list[tuple[str, list[str]]]:
    """The command of each tool that has files, with the config it uses; paths start with `./`, so
    none is read as an option."""
    out: list[tuple[str, list[str]]] = []
    groups = {name: [f"./{p}" for p in paths] for name, paths in groups.items()}
    if groups["prettier"]:
        config = str(STANDARD / "lint" / "prettier.json")
        out.append((
            "prettier",
            ["node", tools["prettier"], "--check", "--no-editorconfig", "--config", config, "--", *groups["prettier"]],
        ))
    if groups["taplo"]:
        own = next((c for c in TAPLO_CONFIGS if (root / c).is_file()), None)
        config = own or str(STANDARD / "lint" / "taplo.toml")
        out.append(("taplo", [tools["taplo"], "fmt", "--check", "--config", config, *groups["taplo"]]))
    if groups["actionlint"]:
        out.append(("actionlint", [tools["actionlint"], *groups["actionlint"]]))
    return out


def matches(data: bytes, digest: str) -> bool:
    """Whether `data` has the pinned `digest`: an npm integrity `sha512-<base64>` or a SHA-256 in hex."""
    if digest.startswith("sha512-"):
        return base64.b64encode(hashlib.sha512(data).digest()).decode() == digest[len("sha512-"):]
    return hashlib.sha256(data).hexdigest() == digest


def install(name: str, into: Path) -> str:
    """Download a pinned tool into `into`, check its digest and return its path (raises on mismatch).

    Prettier is the npm tarball, unpacked, and the path is its `bin/prettier.cjs` for `node`."""
    url, digest = DOWNLOADS[name]
    if name != "prettier" and (platform.system() != "Linux" or platform.machine() not in ("x86_64", "AMD64")):
        raise RuntimeError(f"no pinned {name} for {platform.system()} {platform.machine()}")
    with urllib.request.urlopen(url, timeout=60) as response:
        data = response.read()
    if not matches(data, digest):
        raise RuntimeError(f"{name}: the download from {url} does not match its pinned digest")
    if name == "prettier":
        target = into / f"prettier-{PRETTIER}"
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(target, filter="data")
        return str(target / "package" / "bin" / "prettier.cjs")
    if url.endswith(".tar.gz"):
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            member = archive.extractfile(name)
            if member is None:
                raise RuntimeError(f"{name}: not found in {url}")
            binary = member.read()
    else:
        binary = gzip.decompress(data)
    into.mkdir(parents=True, exist_ok=True)
    path = into / name
    path.write_bytes(binary)
    path.chmod(path.stat().st_mode | stat.S_IXUSR)
    return str(path)


def run_subprocess(cmd: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """Run one tool, keeping its output."""
    return subprocess.run(list(cmd), capture_output=True, text=True)


def lint(
    paths: Sequence[str],
    mode: str,
    run: Runner = run_subprocess,
    get_tool: Callable[[str], str] | None = None,
) -> int:
    """Check `paths` and print the findings as warnings (`report`) or errors (`enforce`)."""
    level = "error" if mode == "enforce" else "warning"
    groups = select(paths)
    if not any(groups.values()):
        print("lint: no YAML, JSON or TOML file changed")
        return 0
    tools: dict[str, str] = {}
    failed = 0
    get = get_tool or (lambda name: install(name, Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "standard-lint"))
    for name in ("prettier", "taplo", "actionlint"):
        if groups[name]:
            try:
                tools[name] = get(name)
            except (OSError, RuntimeError) as e:
                print(f"::{level}::lint: {name} could not be installed: {e}")
                failed += 1
                groups[name] = []
    for name, cmd in commands(groups, tools):
        try:
            result = run(cmd)
        except OSError as e:
            print(f"::{level}::lint: {name} could not run: {e}")
            failed += 1
            continue
        if result.returncode != 0:
            failed += 1
            text = (result.stdout + result.stderr).strip()
            print(f"::{level}::lint: {name} found problems in {len(groups[name])} changed file(s)")
            print(text)
        else:
            print(f"lint: {name} ok on {len(groups[name])} file(s)")
    if not failed:
        return 0
    if mode == "enforce":
        return 1
    print("lint: report mode, nothing fails; a repository enforces it after its formatting commit")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Lint the files a pull request changes, or the files named."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--base")
    parser.add_argument("--head", default="HEAD")
    parser.add_argument("--mode", default=os.environ.get("CONFIG_LINT") or "report")
    parser.add_argument("files", nargs="*")
    args = parser.parse_args(argv)
    if args.mode not in MODES:
        parser.error(f"--mode is one of {', '.join(MODES)}, not {args.mode!r}")
    paths = args.files or (changed(args.base, args.head) if args.base else [])
    return lint(paths, args.mode)


if __name__ == "__main__":
    sys.exit(main())
