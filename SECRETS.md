# Secrets

How every server of `brunolemosdl` and `tenebris-forge` keeps its passwords, keys and tokens: one
way, one tool ([`scripts/secret.py`](scripts/secret.py)). Decided on 2026-12-02 (issue #9); Forja
(`core`) used it first, and `tenebris` moved to it the same week.

## The rule

- A secret lives in a **SOPS file in the Git repository that deploys it**, encrypted with
  [age](https://age-encryption.org): a dotenv file inside a `secrets/` folder
  (`infra/claude/secrets/claude.env`, `arcaforge/secrets/production.env`).
- Each file is encrypted for **Bruno's key** and for **the key of each server that uses it**, as
  the repository's `.sops.yaml` says. A server can decrypt only its own files.
- **Only the deploy decrypts**, on the server, into a root-only file (mode 600). No agent, CI job
  or chat sees a value; they work with names.
- A value is **typed by Bruno at a hidden prompt** (`secret set`) and goes straight into the
  encrypted file. It is never an argument, never printed, never in the shell history or in clear
  on disk, and never pasted in a chat.
- A random value that only Forja's own services share (a token between two of its services, a
  webhook secret it gives an outside service) may be **generated** instead (`secret generate`,
  Bruno's decision of 2026-12-20): the tool makes it from the system's random source and stores it
  in Bruno's vault (Vaultwarden, his personal items) and in the encrypted file, and nobody sees it.
  A secret an outside service issues (an API key, an app password, an OAuth client secret) is
  still typed by Bruno with `secret set`.
- A file the server generates itself (a database password made at setup) is **encrypted on the
  server** (`secret pull`): only the ciphertext leaves it.

This is the GitOps way of keeping secrets (SOPS is a CNCF project). A central vault (OpenBao,
a cloud secret manager) was not chosen: with two servers and one owner it would be one more
service to run and protect, for features not needed here (access logs, short-lived secrets).

## Keys

| Key | Private part | Decrypts |
| --- | --- | --- |
| Bruno | `~/.config/sops/age/keys.txt` in WSL, and on paper in the emergency kit | Everything |
| `core` | `/opt/forja/secrets/core-age.key` (root, 600) | `brunolemosdl/forja` |
| `tenebris` | `/etc/tenebris/age.key` (root, 600) | `tenebris-forge/infra` |

A new server gets its own key (`age-keygen -o <file>` on the server, as root; only the public line
is copied), its recipient in `.sops.yaml`, and `sops updatekeys` on the files it needs.

## The tool

Run it inside the repository, from WSL. It needs `sops` and Bruno's age key; the alias
`secret` points to `~/workspace/personal/.github/scripts/secret.py`. `secret generate` also needs
the Bitwarden CLI unlocked by Bruno (`export BW_SESSION="$(bw unlock --raw)"`).

```bash
secret set <file> <NAME>                     # a hidden prompt; creates the file if it is new
secret set <file> <NAME_B64> --multiline     # a .pem or anything with several lines, as base64
secret generate <file> <NAME> [--bytes 32] [--replace]   # random, into the vault and the file, never shown
secret unset <file> <NAME>
secret rename <file> <OLD> <NEW>             # move a value to a new name, inside the file
secret list <file> ...                       # names, and whether each is set
secret check                                 # every secrets/*.env of the repository decrypts
secret pull <host> <path on the server> <file>   # encrypt there what the server generated
```

`secret rename` is for a name that changes while the value does not (a rename of settings). It
reads the value from `sops decrypt` (a pipe) into the memory of the tool and hands it to
`sops set --value-stdin` under `NEW`, then removes `OLD`: the value is never printed, never an
argument, never logged and never in a clear file. It refuses, and changes nothing, when `OLD` is not
in the file, when `NEW` already is, when the two names are the same, or when the file or a folder
above it is a symbolic link. If a step fails, or Ctrl-C comes between the two writes, the file is
put back as it was. If the process is killed between them (no chance to put it back), the file has
both names: run `secret unset <file> <NEW>`, or `git checkout -- <file>`, and start again.
Running it the other way (`secret rename <file> <NEW> <OLD>`) gives back the same names and the
same values, not the same bytes: `NEW` goes to the end of the file and the ciphertext changes. It
decrypts, so it needs Bruno's age key, like `secret list`.

`secret generate` makes the value with `secrets.token_urlsafe` (32 random bytes unless `--bytes`
says more; at least 16), writes it with `sops set --value-stdin`, then hands the vault a login item
named `NAME (repository) [path]` through `bw create item` on stdin; the value is never an argument,
never printed, never logged and never in a clear file, and `bw`'s answer, which carries it, is
dropped. It refuses a name the file already gives a value unless `--replace`, and a `_B64` name.
If the vault step fails, or Ctrl-C comes, the file is put back as it was (a new file is removed), so
a value never exists only where nobody can read it. Bruno reads it later, if ever, in the vault.

Then commit the file (one commit per change, `chore(<scope>): [TASK-n] ...`), open the pull request
and deploy as the repository says. The value never shows in the diff: only the ciphertext changes.

| Repository | Deploy decrypts with | Restarts |
| --- | --- | --- |
| `brunolemosdl/forja` | `infra/deploy/apply-service.sh`, for each service's `secrets/*.env` | The service's deploy |
| `tenebris-forge/infra` | `./deploy.sh secrets` (`ops/secrets.py`), with the map in `ops/secrets.map` | Never by itself: it says what changed and which service to restart |

## When something goes wrong

- **A value leaked** (a key, a password): change it at its provider first, then `secret set` the
  new one. The old ciphertext stays in Git history, readable by the old keys.
- **A server key leaked or the server is gone:** make a new key, replace its recipient in
  `.sops.yaml`, `sops updatekeys` every file it had, and change every value it could read.
- **Bruno's key lost:** the paper copy in the emergency kit restores it. Without it, each server
  can still decrypt its own files.

## Mail of the company

A server that reads a company mailbox never gets the mailbox's own password. Each one gets an
**app password** of its own (Hostinger: the mailbox needs two-factor authentication; hPanel, the
mailbox's menu, *App passwords*, named after the server). An app password gives full access, so
the code opens the mailbox read-only (IMAP `EXAMINE`) and never sends, moves or deletes. Revoke the
app password of a server and only that server loses access; changing the main password does not
revoke app passwords.
