import base64
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import shutil
import stat
import subprocess
import tempfile
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location("secret", pathlib.Path(__file__).parent.parent / "scripts" / "secret.py")
secret = importlib.util.module_from_spec(spec)
spec.loader.exec_module(secret)


class Secret(unittest.TestCase):
    def test_names(self):
        for good in ("STRIPE_SECRET_KEY", "A", "GITHUB_APP_PRIVATE_KEY_B64"):
            self.assertTrue(secret.NAME.match(good), good)
        for bad in ("stripe", "1KEY", "KEY-NAME", "KEY NAME", ""):
            self.assertFalse(secret.NAME.match(bad), bad)

    def test_secret_paths(self):
        for good in ("secrets/core.env", "infra/claude/secrets/claude.env", "supabase/staging/secrets/staging.env"):
            self.assertTrue(secret.SECRET_PATH.search(good), good)
        for bad in ("secrets.env", "secrets/nested/x.env", "secrets/x.json", "infra/secret/x.env"):
            self.assertFalse(secret.SECRET_PATH.search(bad), bad)

    def test_names_drop_the_values(self):
        found = secret.names("# a comment\nA=1\nB=\nC=x=y\n\n")
        self.assertEqual(found, {"A": True, "B": False, "C": True})

    def test_recipients_are_read_from_the_metadata(self):
        text = ("sops_age__list_0__map_recipient=age1alhnew\n"
                "sops_age__list_1__map_recipient=age128mksy\nsops_mac=ENC[x]\n")
        self.assertEqual(secret.RECIPIENT.findall(text), ["age1alhnew", "age128mksy"])


class RenameRules(unittest.TestCase):
    """The decisions of `secret rename`, with sops replaced by a fake that holds a dict."""

    def run_rename(self, stored, old, new, failing=None):
        calls = []

        def fake_sops(root, *args, data=None):
            verb = next(a for a in args if a in ("decrypt", "set", "unset"))
            calls.append((verb, args, data))
            if verb == "decrypt":
                return json.dumps(stored).encode()
            if verb == failing:
                raise SystemExit(1)
            return b""

        with tempfile.TemporaryDirectory() as root, mock.patch.object(secret, "sops", fake_sops):
            path = pathlib.Path(root, "secrets", "x.env")
            path.parent.mkdir()
            path.write_bytes(b"ciphertext")
            (pathlib.Path(root) / ".sops.yaml").write_text("")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                try:
                    secret.rename_value(root, str(path), old, new)
                    outcome = "renamed"
                except SystemExit:
                    outcome = "refused"
            return outcome, calls, path.read_bytes()

    def test_refuses_when_the_new_name_exists(self):
        outcome, calls, _ = self.run_rename({"OLD_A": "1", "NEW_A": "2"}, "OLD_A", "NEW_A")
        self.assertEqual(outcome, "refused")
        self.assertEqual([c[0] for c in calls], ["decrypt"])

    def test_refuses_when_the_old_name_is_missing(self):
        outcome, calls, _ = self.run_rename({"OTHER": "1"}, "OLD_A", "NEW_A")
        self.assertEqual(outcome, "refused")
        self.assertEqual([c[0] for c in calls], ["decrypt"])

    def test_refuses_the_same_name_and_bad_names(self):
        for old, new in (("A", "A"), ("a", "B"), ("A", "b-c")):
            outcome, calls, _ = self.run_rename({"A": "1"}, old, new)
            self.assertEqual((outcome, calls), ("refused", []), (old, new))

    def test_the_value_goes_to_sops_only_as_stdin(self):
        outcome, calls, _ = self.run_rename({"OLD_A": "s3cr3t-value"}, "OLD_A", "NEW_A")
        self.assertEqual(outcome, "renamed")
        for _, args, _ in calls:
            self.assertNotIn("s3cr3t-value", " ".join(args))
        stdin = [data for verb, _, data in calls if verb == "set"]
        self.assertEqual(stdin, [json.dumps("s3cr3t-value").encode()])

    def test_the_file_is_put_back_when_the_removal_fails(self):
        outcome, _, content = self.run_rename({"OLD_A": "v"}, "OLD_A", "NEW_A", failing="unset")
        self.assertEqual(outcome, "refused")
        self.assertEqual(content, b"ciphertext")


HAVE_SOPS = all(shutil.which(tool) for tool in ("sops", "age-keygen", "git"))
VALUE = "Zx9-th3-v4lue/with=odd chars+and\\backslash\u00e9"


class Sandbox(unittest.TestCase):
    """The real tool on a throwaway repository, key and file: nothing here is a real secret."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        base = pathlib.Path(self.dir.name)
        self.repo, self.tmp, self.bin = base / "repo", base / "tmp", base / "bin"
        for folder in (self.repo / "secrets", self.tmp, self.bin):
            folder.mkdir(parents=True)
        key = base / "age.key"
        made = subprocess.run(["age-keygen", "-o", str(key)], capture_output=True, text=True, check=True)
        recipient = (made.stderr + made.stdout).split("Public key:")[1].split()[0]
        (self.repo / ".sops.yaml").write_text(
            f"creation_rules:\n  - path_regex: secrets/.*\\.env$\n    age: {recipient}\n"
        )
        self.argv_log = base / "argv.log"
        real = shutil.which("sops")
        shim = self.bin / "sops"
        # SHIM_FAIL_UNSET makes every `sops unset` fail: "loud" with a message, "silent" with none
        fail = 'case "$*" in *" unset "*) [ "$SHIM_FAIL_UNSET" = loud ] && echo boom >&2; [ -n "$SHIM_FAIL_UNSET" ] && exit 1;; esac'
        shim.write_text(f'#!/bin/sh\nprintf \'%s\\n\' "$*" >> "{self.argv_log}"\n{fail}\nexec "{real}" "$@"\n')
        shim.chmod(shim.stat().st_mode | stat.S_IEXEC)
        self.env = {
            **os.environ,
            "SOPS_AGE_KEY_FILE": str(key),
            "PATH": f"{self.bin}{os.pathsep}{os.environ['PATH']}",
            "TMPDIR": str(self.tmp),
        }
        subprocess.run(["git", "init", "-q"], cwd=self.repo, check=True)
        self.file = self.repo / "secrets" / "x.env"
        clear = f"OLD_NAME={VALUE}\nOTHER_NAME=keep\n"
        self.file.write_bytes(
            subprocess.run(
                [
                    "sops",
                    "encrypt",
                    "--input-type",
                    "dotenv",
                    "--output-type",
                    "dotenv",
                    "--filename-override",
                    "secrets/x.env",
                    "/dev/stdin",
                ],
                cwd=self.repo,
                env=self.env,
                input=clear.encode(),
                capture_output=True,
                check=True,
            ).stdout
        )

    def secret(self, *args):
        return subprocess.run(
            ["python3", str(pathlib.Path(secret.__file__)), *args],
            cwd=self.repo,
            env=self.env,
            capture_output=True,
            text=True,
            stdin=subprocess.DEVNULL,
            check=False,
        )

    def stored(self):
        out = subprocess.run(
            ["sops", "decrypt", "--input-type", "dotenv", "--output-type", "json", "secrets/x.env"],
            cwd=self.repo,
            env=self.env,
            capture_output=True,
            check=True,
        )
        return json.loads(out.stdout)



@unittest.skipUnless(HAVE_SOPS, "needs sops, age-keygen and git")
class RenameWithSops(Sandbox):
    """`secret rename` in the sandbox."""

    def test_the_key_moves_and_the_value_is_unchanged(self):
        before = self.stored()
        done = self.secret("rename", "secrets/x.env", "OLD_NAME", "NEW_NAME")
        self.assertEqual(done.returncode, 0, done.stderr)
        after = self.stored()
        self.assertEqual(after, {"OTHER_NAME": "keep", "NEW_NAME": before["OLD_NAME"]})

    def test_running_it_the_other_way_undoes_it(self):
        before = self.stored()
        self.assertEqual(self.secret("rename", "secrets/x.env", "OLD_NAME", "NEW_NAME").returncode, 0)
        self.assertEqual(self.secret("rename", "secrets/x.env", "NEW_NAME", "OLD_NAME").returncode, 0)
        self.assertEqual(self.stored(), before)

    def test_it_refuses_and_changes_nothing_when_new_exists_or_old_is_missing(self):
        raw = self.file.read_bytes()
        for old, new in (("OLD_NAME", "OTHER_NAME"), ("MISSING_NAME", "NEW_NAME")):
            refused = self.secret("rename", "secrets/x.env", old, new)
            self.assertEqual(refused.returncode, 1)
            self.assertIn("nothing changed", refused.stderr)
            self.assertEqual(self.file.read_bytes(), raw)

    def test_a_failing_removal_leaves_the_file_as_it_was_and_the_value_unseen(self):
        raw = self.file.read_bytes()
        for mode in ("loud", "silent"):
            self.env["SHIM_FAIL_UNSET"] = mode
            failed = self.secret("rename", "secrets/x.env", "OLD_NAME", "NEW_NAME")
            self.assertEqual(failed.returncode, 1, mode)
            self.assertEqual(self.file.read_bytes(), raw, mode)
            for text in (failed.stdout, failed.stderr, self.argv_log.read_text()):
                self.assertNotIn(VALUE, text)
                self.assertNotIn(json.dumps(VALUE), text)
        self.assertNotIn("Traceback", failed.stderr)

    def test_it_refuses_a_symbolic_link_to_the_file_or_to_its_folder(self):
        outside = pathlib.Path(self.dir.name) / "outside"
        (outside / "secrets").mkdir(parents=True)
        elsewhere = outside / "secrets" / "x.env"
        elsewhere.write_bytes(self.file.read_bytes())
        (self.repo / "secrets" / "link.env").symlink_to(elsewhere)
        (self.repo / "linked").symlink_to(outside)
        raw = elsewhere.read_bytes()
        for given in ("secrets/link.env", "linked/secrets/x.env"):
            refused = self.secret("rename", given, "OLD_NAME", "NEW_NAME")
            self.assertEqual(refused.returncode, 1, given)
            self.assertIn("symbolic link", refused.stderr)
            self.assertEqual(elsewhere.read_bytes(), raw)

    def test_the_value_never_reaches_output_arguments_or_a_clear_file(self):
        done = self.secret("rename", "secrets/x.env", "OLD_NAME", "NEW_NAME")
        self.assertEqual(done.returncode, 0)
        needles = (VALUE, VALUE.encode().hex(), json.dumps(VALUE))
        # the output of the tool, and the arguments of every sops call it made
        for text in (done.stdout, done.stderr, self.argv_log.read_text()):
            for needle in needles:
                self.assertNotIn(needle, text)
        self.assertIn("NEW_NAME", self.argv_log.read_text())
        # every file left behind: the temp folder, and the repository outside .git objects
        left = [p for p in self.tmp.rglob("*") if p.is_file()]
        left += [p for p in self.repo.rglob("*") if p.is_file() and ".git" not in p.parts]
        self.assertTrue(left)
        for path in left:
            self.assertNotIn(VALUE.encode(), path.read_bytes(), str(path))
            self.assertNotIn(json.dumps(VALUE).encode(), path.read_bytes(), str(path))


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless(HAVE_SOPS, "needs sops, age-keygen and git")
class GenerateWithSops(Sandbox):
    """`secret generate` on the throwaway repository, with a fake `bw` that records its arguments and keeps
    the item it was given (stdin) where the test reads it, as Bruno's vault would."""

    def setUp(self):
        super().setUp()
        base = pathlib.Path(self.dir.name)
        self.bw_log, self.vault = base / "bw-argv.log", base / "vault"
        self.vault.mkdir()
        fake = self.bin / "bw"
        # BW_FAIL makes `bw create` fail, so the file has to be put back
        fake.write_text(
            "#!/bin/sh\n"
            f'printf \'%s\\n\' "$*" >> "{self.bw_log}"\n'
            '[ -n "$BW_FAIL" ] && { echo "vault is locked" >&2; exit 1; }\n'
            f'cat > "{self.vault}/$(date +%s%N).b64"\n'
            'echo \'{"object":"item","login":{"password":"echoed"}}\'\n'
        )
        fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
        self.env["BW_SESSION"] = "throwaway-session"

    def items(self):
        return [json.loads(base64.b64decode(p.read_bytes())) for p in sorted(self.vault.iterdir())]

    def test_the_value_is_random_and_the_same_in_the_file_and_the_vault(self):
        done = self.secret("generate", "secrets/x.env", "NEW_TOKEN")
        self.assertEqual(done.returncode, 0, done.stderr)
        stored = self.stored()
        self.assertEqual(stored["OTHER_NAME"], "keep")
        value = stored["NEW_TOKEN"]
        self.assertGreaterEqual(len(value), 43)
        [item] = self.items()
        self.assertEqual(item["login"]["password"], value)
        self.assertEqual(item["name"], "NEW_TOKEN (repo) [secrets/x.env]")
        self.assertEqual(item["type"], 1)
        self.assertEqual(self.secret("generate", "secrets/x.env", "SECOND_TOKEN").returncode, 0)
        self.assertNotEqual(self.stored()["SECOND_TOKEN"], value)

    def test_the_value_never_reaches_output_arguments_or_a_clear_file(self):
        done = self.secret("generate", "secrets/x.env", "NEW_TOKEN")
        self.assertEqual(done.returncode, 0, done.stderr)
        value = self.stored()["NEW_TOKEN"]
        self.assertIn("nobody saw it", done.stdout)
        for text in (done.stdout, done.stderr, self.argv_log.read_text(), self.bw_log.read_text()):
            self.assertNotIn(value, text)
        self.assertEqual(self.bw_log.read_text(), "create item\n")
        left = [p for p in self.tmp.rglob("*") if p.is_file()]
        left += [p for p in self.repo.rglob("*") if p.is_file() and ".git" not in p.parts]
        for path in left:
            self.assertNotIn(value.encode(), path.read_bytes(), str(path))

    def test_a_new_file_is_created_encrypted(self):
        done = self.secret("generate", "secrets/new.env", "FRESH_TOKEN")
        self.assertEqual(done.returncode, 0, done.stderr)
        raw = (self.repo / "secrets" / "new.env").read_text()
        self.assertIn("sops_mac=", raw)
        self.assertIn("FRESH_TOKEN=ENC[", raw)

    def test_it_refuses_a_name_with_a_value_unless_replace(self):
        raw = self.file.read_bytes()
        refused = self.secret("generate", "secrets/x.env", "OTHER_NAME")
        self.assertEqual(refused.returncode, 1)
        self.assertIn("nothing changed", refused.stderr)
        self.assertEqual(self.file.read_bytes(), raw)
        self.assertEqual(self.items(), [])
        done = self.secret("generate", "secrets/x.env", "OTHER_NAME", "--replace")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotEqual(self.stored()["OTHER_NAME"], "keep")

    def test_a_failing_vault_puts_the_file_back_and_a_new_file_is_removed(self):
        raw = self.file.read_bytes()
        self.env["BW_FAIL"] = "1"
        failed = self.secret("generate", "secrets/x.env", "NEW_TOKEN")
        self.assertEqual(failed.returncode, 1)
        self.assertIn("vault is locked", failed.stderr)
        self.assertNotIn("Traceback", failed.stderr)
        self.assertEqual(self.file.read_bytes(), raw)
        self.assertEqual(self.secret("generate", "secrets/other.env", "NEW_TOKEN").returncode, 1)
        self.assertFalse((self.repo / "secrets" / "other.env").exists())

    def test_it_refuses_without_an_unlocked_vault_small_sizes_and_b64_names(self):
        raw = self.file.read_bytes()
        del self.env["BW_SESSION"]
        self.assertIn("unlock the vault", self.secret("generate", "secrets/x.env", "NEW_TOKEN").stderr)
        self.env["BW_SESSION"] = "throwaway-session"
        self.assertEqual(self.secret("generate", "secrets/x.env", "NEW_TOKEN", "--bytes", "8").returncode, 1)
        self.assertEqual(self.secret("generate", "secrets/x.env", "KEY_B64").returncode, 1)
        self.assertEqual(self.file.read_bytes(), raw)
        self.assertFalse(self.bw_log.exists())
