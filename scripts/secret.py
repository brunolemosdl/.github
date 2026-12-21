#!/usr/bin/env python3
"""secret: the one way to keep the secrets of a server (SECRETS.md).

Secrets live in SOPS files (dotenv, encrypted with age) under a `secrets/` folder of the
repository that deploys them, and only the deploy decrypts them on the server. A value is typed at
a hidden prompt and goes straight into the encrypted file: it is never printed, never an argument,
never in the shell history and never written in clear on this computer. A random value Forja's
own services share (not one an outside service issues) may instead be generated: `secret generate`
makes it here, keeps it in Bruno's vault and the encrypted file, and nobody sees it.

    secret set <file> <NAME>              type a value (a hidden prompt)
    secret generate <file> <NAME>         a random value, into the vault and the file, never shown
    secret set <file> <NAME_B64> --multiline   paste several lines (a .pem); stored as base64
    secret unset <file> <NAME>            remove one value
    secret rename <file> <OLD> <NEW>      move a value to a new name, inside the encrypted file
    secret list <file> ...                names only, and whether each is set
    secret check                          every secrets/*.env of the repository decrypts
    secret pull <host> <path> <file>      encrypt on the server a file it generates; only the
                                          ciphertext comes back

Run it inside the repository. It needs `sops` and, to read, the age key in
~/.config/sops/age/keys.txt; `generate` also needs the Bitwarden CLI `bw` unlocked
(`export BW_SESSION="$(bw unlock --raw)"`). Standard library only.
"""

from __future__ import annotations

import argparse
import base64
import getpass
import json
import os
import re
import secrets
import subprocess
import sys
import termios

NAME = re.compile(r"^[A-Z][A-Z0-9_]*$")
SECRET_PATH = re.compile(r"(^|/)secrets/[^/]+\.env$")
DOTENV = ["--input-type", "dotenv", "--output-type", "dotenv"]
RECIPIENT = re.compile(r"^sops_age__list_\d+__map_recipient=(age1[0-9a-z]+)$", re.M)


def fail(message: str) -> None:
    print(f"secret: {message}", file=sys.stderr)
    sys.exit(1)


def repository() -> str:
    found = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if found.returncode:
        fail("run it inside a repository")
    return found.stdout.strip()


def target(root: str, file: str) -> str:
    """The file's path relative to the repository, checked against the secrets rule."""
    path = os.path.relpath(os.path.abspath(file), root)
    if path.startswith("..") or not SECRET_PATH.search(path):
        fail(f"{file}: a secret file is a .env inside a secrets/ folder of this repository")
    # a link in the path (the file or any folder above it) could send the write outside the repository
    walked = root
    for part in path.split(os.sep):
        walked = os.path.join(walked, part)
        if os.path.islink(walked):
            fail(f"{file}: {os.path.relpath(walked, root)} is a symbolic link; use the real path")
    inside = os.path.commonpath([os.path.realpath(root), os.path.realpath(os.path.join(root, path))])
    if inside != os.path.realpath(root):
        fail(f"{file}: it resolves outside this repository")
    if not os.path.exists(os.path.join(root, ".sops.yaml")):
        fail("this repository has no .sops.yaml (SECRETS.md, 'A new repository')")
    return path


def sops(root: str, *args: str, data: bytes | None = None) -> bytes:
    run = subprocess.run(["sops", *args], cwd=root, input=data, capture_output=True)
    if run.returncode:
        # sops never puts a value in its errors; keep only the last lines
        lines = run.stderr.decode(errors="replace").strip().splitlines()
        fail("sops: " + (lines[-1][:300] if lines else f"exit {run.returncode}"))
    return run.stdout


def names(dotenv: str) -> dict[str, bool]:
    """Each name of a decrypted dotenv and whether it has a value; the values are dropped."""
    found = {}
    for line in dotenv.splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            found[key.strip()] = bool(value.strip())
    return found


def hidden(prompt: str, multiline: bool) -> str:
    if not multiline:
        return getpass.getpass(f"{prompt} (hidden): ").strip()
    print(f"{prompt}: paste it, then Ctrl-D on an empty line (hidden)", file=sys.stderr)
    tty = sys.stdin.isatty()
    if tty:
        old = termios.tcgetattr(sys.stdin)
        quiet = termios.tcgetattr(sys.stdin)
        quiet[3] &= ~termios.ECHO
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, quiet)
    try:
        text = sys.stdin.read()
    finally:
        if tty:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old)
    return text.strip("\n")


def recipients(root: str, path: str) -> list[str]:
    """The age recipients .sops.yaml gives this path, found by encrypting a placeholder."""
    out = sops(root, "encrypt", *DOTENV, "--filename-override", path, "/dev/stdin", data=b"PLACEHOLDER=x\n")
    found = RECIPIENT.findall(out.decode())
    if not found:
        fail(f".sops.yaml gives {path} no age recipient")
    return found


def set_value(root: str, file: str, name: str, multiline: bool) -> None:
    path = target(root, file)
    if not NAME.match(name):
        fail("the name is UPPER_SNAKE_CASE")
    if multiline and not name.endswith("_B64"):
        fail("a value of several lines is stored as base64: end its name with _B64")
    value = hidden(name, multiline)
    if not value:
        fail("nothing typed; nothing changed")
    if multiline:
        value = base64.b64encode(value.encode() + b"\n").decode()
    full = os.path.join(root, path)
    if not os.path.exists(full):
        os.makedirs(os.path.dirname(full), exist_ok=True)
        # a new file starts with this one name, empty, so the value never sits in clear on disk
        created = sops(root, "encrypt", *DOTENV, "--filename-override", path, "/dev/stdin", data=f"{name}=\n".encode())
        with open(full, "wb") as out:
            out.write(created)
    sops(root, *DOTENV, "set", "--value-stdin", path, f'["{name}"]', data=json.dumps(value).encode())
    print(f"{name} stored in {path} (encrypted)")


VAULT_NAME = "{name} ({repo}) [{path}]"
MIN_BYTES = 16


def bw(*args: str, data: bytes | None = None) -> bytes:
    """Runs the Bitwarden CLI; its output is returned, never printed (an item carries its value)."""
    try:
        run = subprocess.run(["bw", *args], input=data, capture_output=True)
    except FileNotFoundError:
        fail("the Bitwarden CLI `bw` is not installed")
    if run.returncode:
        lines = run.stderr.decode(errors="replace").strip().splitlines()
        fail("bw: " + (lines[-1][:300] if lines else f"exit {run.returncode}"))
    return run.stdout


def vault_item(name: str, value: str, note: str) -> bytes:
    """The vault's login item for a generated value, encoded as `bw create item` reads it from stdin."""
    item = {
        "type": 1,
        "name": name,
        "notes": note,
        "login": {"username": None, "password": value, "uris": []},
        "favorite": False,
        "reprompt": 1,
    }
    return base64.b64encode(json.dumps(item).encode())


def generate_value(root: str, file: str, name: str, size: int, replace: bool) -> None:
    """Makes a random value (`secrets.token_urlsafe`, the system's CSPRNG) and stores it twice, never
    shown: as a login item of Bruno's personal vault (`bw create item`, the item on stdin) and in the
    encrypted file (`sops set --value-stdin`). It is never an argument, never printed and never in a
    clear file. For a value Forja's own services share; a key an outside service issues is typed with
    `set`. It refuses a name the file already gives a value unless `--replace`, and if the vault step
    fails the file is put back as it was, so the value never exists only where nobody can read it."""
    path = target(root, file)
    if not NAME.match(name):
        fail("the name is UPPER_SNAKE_CASE")
    if name.endswith("_B64"):
        fail("a generated value is one line; a _B64 name is for a pasted file")
    if size < MIN_BYTES:
        fail(f"at least {MIN_BYTES} random bytes")
    if not os.environ.get("BW_SESSION"):
        fail('unlock the vault first: export BW_SESSION="$(bw unlock --raw)"')
    full = os.path.join(root, path)
    existed = os.path.exists(full)
    if existed and names(sops(root, "decrypt", *DOTENV, path).decode()).get(name) and not replace:
        fail(f"{name} already has a value in {path}; nothing changed (--replace to change it)")
    before = None
    if existed:
        with open(full, "rb") as f:
            before = f.read()
    value = secrets.token_urlsafe(size)
    try:
        if not existed:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            created = sops(root, "encrypt", *DOTENV, "--filename-override", path, "/dev/stdin", data=f"{name}=\n".encode())
            with open(full, "wb") as out:
                out.write(created)
        sops(root, *DOTENV, "set", "--value-stdin", path, f'["{name}"]', data=json.dumps(value).encode())
        repo = os.path.basename(root)
        label = VAULT_NAME.format(name=name, repo=repo, path=path)
        note = f"Generated by `secret generate` for {path} of {repo}; the deploy reads it from there."
        bw("create", "item", data=vault_item(label, value, note))
    except BaseException:  # any failure and Ctrl-C too: the file never keeps a value the vault lacks
        if before is None:
            if os.path.exists(full):
                os.remove(full)
        else:
            with open(full, "wb") as f:
                f.write(before)
        raise
    finally:
        del value
    print(f"{name} generated into {path} (encrypted) and the vault item '{label}'; nobody saw it")


def unset_value(root: str, file: str, name: str) -> None:
    path = target(root, file)
    sops(root, *DOTENV, "unset", path, f'["{name}"]')
    print(f"{name} removed from {path}")


def rename_value(root: str, file: str, old: str, new: str) -> None:
    """Moves the value of OLD to NEW inside the encrypted file; the value only lives in this process.

    It is read from sops' decrypted output (a pipe) and goes back through `sops set --value-stdin`,
    so it is never an argument, never printed and never written in clear. If a step fails, or Ctrl-C
    comes between them, the file is put back as it was (the ciphertext copy is safe to hold), so a
    refusal or a failure changes nothing. Run it the other way (`rename <file> NEW OLD`) to undo it.
    """
    path = target(root, file)
    if not NAME.match(old) or not NAME.match(new):
        fail("the names are UPPER_SNAKE_CASE")
    if old == new:
        fail("the old and the new name are the same; nothing changed")
    full = os.path.join(root, path)
    if not os.path.exists(full):
        fail(f"{path} does not exist")
    values = json.loads(sops(root, "decrypt", "--input-type", "dotenv", "--output-type", "json", path))
    if old not in values:
        fail(f"{old} is not in {path}; nothing changed")
    if new in values:
        fail(f"{new} is already in {path}; nothing changed")
    value = values[old]
    del values
    with open(full, "rb") as f:
        before = f.read()
    try:
        sops(root, *DOTENV, "set", "--value-stdin", path, f'["{new}"]', data=json.dumps(value).encode())
        sops(root, *DOTENV, "unset", path, f'["{old}"]')
    except BaseException:  # any failure and Ctrl-C too: the file never keeps both names
        with open(full, "wb") as f:
            f.write(before)
        raise
    print(f"{old} renamed to {new} in {path} (encrypted)")


def list_names(root: str, files: list[str]) -> None:
    for file in files:
        path = target(root, file)
        found = names(sops(root, "decrypt", *DOTENV, path).decode())
        print(path)
        for key, has in sorted(found.items()):
            print(f"  {key:<40} {'set' if has else 'EMPTY'}")


def check(root: str) -> None:
    tracked = subprocess.run(["git", "ls-files"], cwd=root, capture_output=True, text=True).stdout.split()
    files = [f for f in tracked if SECRET_PATH.search(f)]
    if not files:
        print("no secret files in this repository")
        return
    bad = 0
    for path in files:
        run = subprocess.run(["sops", "decrypt", *DOTENV, path], cwd=root, capture_output=True)
        with open(os.path.join(root, path)) as f:
            keys = RECIPIENT.findall(f.read())
        if run.returncode:
            bad += 1
            print(f"FAIL {path}: does not decrypt here")
            continue
        print(f"ok   {path}: {len(names(run.stdout.decode()))} names, {len(keys)} recipients")
    if bad:
        sys.exit(1)


def pull(root: str, host: str, remote: str, file: str) -> None:
    """Encrypts on the host a dotenv file it generated, with this path's recipients."""
    path = target(root, file)
    if not re.fullmatch(r"/[A-Za-z0-9._/@+-]+", remote):
        fail("give the file's absolute path on the server")
    age = ",".join(recipients(root, path))
    command = f"sudo -n sops encrypt {' '.join(DOTENV)} --age {age} {remote}"
    run = subprocess.run(["ssh", "-o", "BatchMode=yes", host, command], stdin=subprocess.DEVNULL, capture_output=True)
    if run.returncode or b"sops_mac=" not in run.stdout:
        fail(f"{host}: {run.stderr.decode(errors='replace').strip()[-300:] or 'no encrypted output'}")
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as out:
        out.write(run.stdout)
    print(f"{host}:{remote} -> {path} (encrypted on the server, {len(age.split(','))} recipients)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    one = commands.add_parser("set", help="type a value")
    one.add_argument("file")
    one.add_argument("name")
    one.add_argument("--multiline", action="store_true", help="paste several lines; stored as base64")
    make = commands.add_parser("generate", help="a random value into the vault and the file, never shown")
    make.add_argument("file")
    make.add_argument("name")
    make.add_argument("--bytes", type=int, default=32, help="random bytes (default 32, at least 16)")
    make.add_argument("--replace", action="store_true", help="change a value the file already has")
    drop = commands.add_parser("unset", help="remove a value")
    drop.add_argument("file")
    drop.add_argument("name")
    move = commands.add_parser("rename", help="move a value to a new name")
    move.add_argument("file")
    move.add_argument("old")
    move.add_argument("new")
    show = commands.add_parser("list", help="names only")
    show.add_argument("files", nargs="+")
    commands.add_parser("check", help="every secret file decrypts")
    fetch = commands.add_parser("pull", help="encrypt on the server a file it generates")
    fetch.add_argument("host")
    fetch.add_argument("remote")
    fetch.add_argument("file")
    args = parser.parse_args()
    root = repository()
    if args.command == "set":
        set_value(root, args.file, args.name, args.multiline)
    elif args.command == "generate":
        generate_value(root, args.file, args.name, args.bytes, args.replace)
    elif args.command == "unset":
        unset_value(root, args.file, args.name)
    elif args.command == "rename":
        rename_value(root, args.file, args.old, args.new)
    elif args.command == "list":
        list_names(root, args.files)
    elif args.command == "check":
        check(root)
    else:
        pull(root, args.host, args.remote, args.file)


if __name__ == "__main__":
    main()
