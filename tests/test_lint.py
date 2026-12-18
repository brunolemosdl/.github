import contextlib
import importlib.util
import io
import os
import pathlib
import subprocess
import tempfile
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location("lint", pathlib.Path(__file__).parent.parent / "scripts" / "lint.py")
lint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lint)


def done(code: int, out: str = "") -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess([], code, out, "")


class Lint(unittest.TestCase):
    """The config job of policy.yml: changed YAML, JSON and TOML files only, report or enforce."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cwd = os.getcwd()
        os.chdir(tmp.name)
        self.addCleanup(os.chdir, cwd)
        for path in (
            "a.yaml", "b.json", "c.jsonc", "pyproject.toml", "package-lock.json", "pnpm-lock.yaml",
            ".github/workflows/ci.yml", ".github/workflows/sub/x.yml", "README.md", "app.py",
        ):
            pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
            pathlib.Path(path).write_text("x\n")

    def run_lint(self, paths, mode, code=0):
        calls = []

        def run(cmd):
            calls.append(list(cmd))
            return done(code, "[warn] a.yaml")

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = lint.lint(paths, mode, run, get_tool=lambda name: f"/bin/{name}")
        return result, calls, out.getvalue()

    def test_each_tool_gets_only_its_changed_files(self):
        groups = lint.select([
            "a.yaml", "b.json", "c.jsonc", "pyproject.toml", "package-lock.json", "pnpm-lock.yaml",
            ".github/workflows/ci.yml", ".github/workflows/sub/x.yml", "README.md", "app.py", "gone.yml",
        ])
        self.assertEqual(groups["prettier"], ["a.yaml", "b.json", "c.jsonc", ".github/workflows/ci.yml", ".github/workflows/sub/x.yml"])
        self.assertEqual(groups["taplo"], ["pyproject.toml"])
        self.assertEqual(groups["actionlint"], [".github/workflows/ci.yml"])

    def test_prettier_always_uses_the_standards_config_and_paths_are_never_options(self):
        cmds = dict(lint.commands({"prettier": ["-x.json"], "taplo": [], "actionlint": []}, {"prettier": "/p/prettier.cjs"}))
        self.assertEqual(cmds["prettier"][:5], ["node", "/p/prettier.cjs", "--check", "--no-editorconfig", "--config"])
        self.assertTrue(cmds["prettier"][5].endswith("lint/prettier.json"))
        self.assertEqual(cmds["prettier"][-1], "./-x.json")

    def test_taplo_uses_the_repositorys_config_when_it_has_one(self):
        groups = {"prettier": [], "taplo": ["pyproject.toml"], "actionlint": []}
        standard = dict(lint.commands(groups, {"taplo": "taplo"}))["taplo"]
        self.assertTrue(standard[4].endswith("lint/taplo.toml"))
        pathlib.Path(".taplo.toml").write_text("")
        own = dict(lint.commands(groups, {"taplo": "taplo"}))["taplo"]
        self.assertEqual(own[3:], ["--config", ".taplo.toml", "./pyproject.toml"])

    def test_nothing_changed_runs_nothing(self):
        code, calls, out = self.run_lint(["README.md", "app.py"], "enforce")
        self.assertEqual((code, calls), (0, []))
        self.assertIn("no YAML, JSON or TOML file changed", out)

    def test_report_warns_and_passes(self):
        code, calls, out = self.run_lint(["a.yaml", "pyproject.toml", ".github/workflows/ci.yml"], "report", code=1)
        self.assertEqual(code, 0)
        self.assertEqual([c[0:2] for c in calls], [["node", "/bin/prettier"], ["/bin/taplo", "fmt"], ["/bin/actionlint", "./.github/workflows/ci.yml"]])
        self.assertIn("::warning::lint: prettier found problems", out)
        self.assertNotIn("::error::", out)

    def test_enforce_fails_on_a_finding(self):
        code, _, out = self.run_lint(["a.yaml"], "enforce", code=1)
        self.assertEqual(code, 1)
        self.assertIn("::error::lint: prettier found problems in 1 changed file(s)", out)
        self.assertEqual(self.run_lint(["a.yaml"], "enforce", code=0)[0], 0)

    def test_a_tool_that_cannot_be_installed_fails_only_in_enforce(self):
        def broken(name):
            raise RuntimeError("offline")

        for mode, expected in (("report", 0), ("enforce", 1)):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = lint.lint(["pyproject.toml"], mode, lambda cmd: done(0), get_tool=broken)
            self.assertEqual(code, expected, mode)
            self.assertIn("taplo could not be installed", out.getvalue())

    def test_a_missing_runtime_is_a_finding_not_a_crash(self):
        def missing(cmd):
            raise FileNotFoundError("npx")

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(lint.lint(["a.yaml"], "report", missing, lambda name: name), 0)
            self.assertEqual(lint.lint(["a.yaml"], "enforce", missing, lambda name: name), 1)
        self.assertIn("prettier could not run", out.getvalue())

    def test_a_download_that_does_not_match_its_digest_is_refused(self):
        response = mock.MagicMock()
        response.__enter__.return_value.read.return_value = b"not the binary"
        with mock.patch.object(lint.platform, "system", return_value="Linux"), \
                mock.patch.object(lint.platform, "machine", return_value="x86_64"), \
                mock.patch.object(lint.urllib.request, "urlopen", return_value=response):
            for name in ("taplo", "prettier"):
                with self.assertRaisesRegex(RuntimeError, "does not match its pinned digest"):
                    lint.install(name, pathlib.Path("bin"))
        self.assertFalse(pathlib.Path("bin").exists())

    def test_prettier_comes_from_the_npm_registry_pinned_by_its_sha512_integrity(self):
        url, digest = lint.DOWNLOADS["prettier"]
        self.assertTrue(url.startswith("https://registry.npmjs.org/prettier/-/prettier-"))
        self.assertTrue(digest.startswith("sha512-"))
        self.assertTrue(lint.matches(b"abc", "sha512-3a81oZNherrMQXNJriBBMRLm+k6JqX6iCp7u5ktV05ohkpkqJ0/BqDa6PCOj/uu9RU1EI2Q86A4qmslPpUyknw=="))
        self.assertFalse(lint.matches(b"abd", "sha512-3a81oZNherrMQXNJriBBMRLm+k6JqX6iCp7u5ktV05ohkpkqJ0/BqDa6PCOj/uu9RU1EI2Q86A4qmslPpUyknw=="))
        self.assertTrue(lint.matches(b"abc", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"))

    def test_an_unknown_mode_is_refused(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            lint.main(["--mode", "strict", "a.yaml"])


if __name__ == "__main__":
    unittest.main()
