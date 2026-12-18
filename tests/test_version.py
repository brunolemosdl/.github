"""Tests of scripts/version.py: fixture commit lists for the bump, throwaway git repositories for the rest.

python3 -m unittest discover -s tests
"""

from __future__ import annotations

import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location("version", Path(__file__).parent.parent / "scripts" / "version.py")
version = importlib.util.module_from_spec(spec)
sys.modules["version"] = version
spec.loader.exec_module(version)
Commit = version.Commit

REAL_RUN = subprocess.run
ENV = {
    "GIT_AUTHOR_NAME": "Tester",
    "GIT_AUTHOR_EMAIL": "tester@example.com",
    "GIT_COMMITTER_NAME": "Tester",
    "GIT_COMMITTER_EMAIL": "tester@example.com",
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_NOSYSTEM": "1",
}


def commits(*subjects: str) -> list[Commit]:
    return [Commit(s) for s in subjects]


class TestBump(unittest.TestCase):
    def test_feat_is_minor_and_fix_perf_revert_are_patch(self) -> None:
        self.assertEqual(
            version.next_version("v0.3.2", commits("feat(app): [TASK-1] add a screen (#1)")), "v0.4.0"
        )
        for kind in ("fix", "perf", "revert"):
            with self.subTest(kind=kind):
                self.assertEqual(
                    version.next_version("v0.3.2", commits(f"{kind}(core): [TASK-1] x (#2)")), "v0.3.3"
                )

    def test_the_highest_change_decides(self) -> None:
        batch = commits(
            "fix(core): [TASK-1] a", "feat(app): [TASK-2] b", "fix(core): [TASK-3] c", "docs(state): d"
        )
        self.assertEqual(version.next_version("v1.2.3", batch), "v1.3.0")

    def test_other_types_and_free_text_publish_nothing(self) -> None:
        for subject in (
            "docs(state): [TASK-3] say more",
            "chore(deps): bump",
            "ci(checks): pin",
            "test(x): more",
            "style(x): format",
            "build(x): image",
            "refactor(core): [TASK-4] rename",
            "Merge branch 'x'",
            "update things",
        ):
            with self.subTest(subject=subject):
                self.assertIsNone(version.next_version("v0.1.0", commits(subject)))

    def test_a_breaking_change_is_major_after_1_0_0_and_minor_before(self) -> None:
        self.assertEqual(
            version.next_version("v1.4.2", commits("feat(api)!: [TASK-1] drop a field")), "v2.0.0"
        )
        self.assertEqual(
            version.next_version("v1.4.2", commits("fix(api)!: [TASK-1] drop a field")), "v2.0.0"
        )
        self.assertEqual(
            version.next_version("v0.4.2", commits("feat(api)!: [TASK-1] drop a field")), "v0.5.0"
        )
        body = [Commit("feat(api): [TASK-1] x", "BREAKING CHANGE: a field is gone")]
        self.assertEqual(version.next_version("v1.0.0", body), "v2.0.0")

    def test_a_breaking_docs_or_chore_still_publishes_nothing(self) -> None:
        self.assertIsNone(version.next_version("v1.0.0", commits("chore(repo)!: [TASK-1] move")))

    def test_the_first_version_is_0_1_0(self) -> None:
        self.assertEqual(version.next_version(None, []), "v0.1.0")
        self.assertEqual(version.next_version(None, commits("docs(x): y")), "v0.1.0")

    def test_stable_makes_the_next_version_1_0_0_whatever_it_carries(self) -> None:
        self.assertEqual(
            version.next_version("v0.7.3", commits("feat(app): [TASK-1] x"), stable=True), "v1.0.0"
        )
        self.assertEqual(version.next_version("v0.7.3", commits("docs(x): y"), stable=True), "v1.0.0")
        self.assertEqual(version.next_version("v0.7.3", [], stable=True), "v1.0.0")
        self.assertIsNone(version.next_version("v1.0.0", commits("docs(x): y"), stable=True))
        self.assertEqual(version.next_version("v1.0.0", commits("fix(x): y"), stable=True), "v1.0.1")

    def test_renovate_titles_bump_by_their_type(self) -> None:
        self.assertEqual(
            version.next_version("v1.2.3", commits("fix(deps): update module go.mau.fi/whatsmeow digest to 0a1b2c3 (#40)")),
            "v1.2.4",
        )
        self.assertIsNone(
            version.next_version("v1.2.3", commits("chore(deps): update actions/checkout action to v7 (#41)"))
        )
        self.assertEqual(
            version.next_version("v1.2.3", commits("chore(deps)!: update dependency node to v24 (#42)")), None
        )

    def test_not_stable_stays_0_x_with_a_breaking_change(self) -> None:
        self.assertEqual(
            version.next_version("v0.7.3", commits("feat(a)!: [TASK-1] x"), stable=False), "v0.8.0"
        )


class TestNotes(unittest.TestCase):
    def test_sections_and_what_is_left_out(self) -> None:
        batch = commits(
            "feat(app): [TASK-1] add a screen (#10)",
            "fix(core): [TASK-2] stop a loop (#11)",
            "fix(security-gateway): [TASK-3] close a hole (#12)",
            "perf(core): [TASK-4] faster (#13)",
            "revert(app): [TASK-5] back out (#14)",
            "feat(api)!: [TASK-6] drop a field (#15)",
            "docs(state): [TASK-7] words (#16)",
            "refactor(core): [TASK-8] rename (#17)",
        )
        text = version.notes("v0.2.0", batch)
        self.assertEqual(
            text,
            "## v0.2.0\n\n"
            "### Added\n\n- app: Add a screen (#10)\n\n"
            "### Changed\n\n- core: Faster (#13)\n- api: Drop a field (breaking) (#15)\n\n"
            "### Removed\n\n- app: Back out (#14)\n\n"
            "### Fixed\n\n- core: Stop a loop (#11)\n\n"
            "### Security\n\n- security-gateway: Close a hole (#12)\n",
        )

    def test_a_breaking_change_of_a_silent_type_is_listed_but_moves_nothing(self) -> None:
        batch = [
            Commit("refactor(core)!: [TASK-1] rename a field (#1)"),
            Commit("chore(repo): [TASK-2] drop a flag (#2)", "BREAKING CHANGE: the flag is gone"),
            Commit("refactor(core): [TASK-3] tidy (#3)"),
        ]
        self.assertIsNone(version.next_version("v1.0.0", batch))
        text = version.notes("v1.0.1", [*batch, Commit("fix(core): [TASK-4] x (#4)")])
        self.assertIn(
            "### Changed\n\n- core: Rename a field (breaking) (#1)\n- repo: Drop a flag (breaking) (#2)", text
        )
        self.assertNotIn("Tidy", text)

    def test_a_login_in_a_note_is_in_backticks(self) -> None:
        text = version.notes(
            "v0.2.0", commits("fix(core): [TASK-1] thanks @octocat and @org/team, mail a@b.com (#1)")
        )
        self.assertIn("Thanks `@octocat` and `@org/team`, mail a@b.com", text)
        self.assertEqual(version.plain("already `@x` ok"), "already `@x` ok")

    def test_the_compare_link_needs_the_last_tag_and_the_repository(self) -> None:
        batch = commits("fix(core): [TASK-1] x (#1)")
        self.assertTrue(
            version.notes("v0.2.1", batch, previous="v0.2.0", repo="brunolemosdl/forja").endswith(
                "\n\nCompare: https://github.com/brunolemosdl/forja/compare/v0.2.0...v0.2.1\n"
            )
        )
        self.assertNotIn("Compare", version.notes("v0.1.0", batch, first=True, repo="brunolemosdl/forja"))
        self.assertNotIn("Compare", version.notes("v0.2.1", batch, previous="v0.2.0"))
        self.assertNotIn("Compare", version.notes("v0.2.1", batch, previous="v0.2.0", repo="a b/$(id)"))

    def test_the_first_version_says_so(self) -> None:
        text = version.notes("v0.1.0", commits("feat(app): [TASK-1] x (#1)"), first=True)
        self.assertIn("The first version. Earlier history is in Git.", text)
        self.assertIn("- app: X (#1)", text)


class GitCase(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        patcher = mock.patch.dict(os.environ, ENV)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git("init", "-q", "-b", "main")

    def git(self, *args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=self.repo, capture_output=True, text=True, check=True
        ).stdout.strip()

    def commit(self, subject: str, body: str = "", files: dict[str, str] | None = None) -> str:
        for name, text in (files or {"file.txt": subject + body}).items():
            (self.repo / name).write_text(text, encoding="utf-8")
            self.git("add", name)
        self.git("commit", "-q", "-m", subject + (f"\n\n{body}" if body else ""))
        return self.git("rev-parse", "HEAD")

    def start(self, stable: bool = False) -> None:
        self.commit("feat(old): [TASK-0] history before the versions (#1)")
        self.commit(
            "chore(repo): [TASK-2156] versions after the deploy (#2)",
            files={"version.toml": f"stable = {'true' if stable else 'false'}\n"},
        )

    def set_stable(self, value: bool) -> str:
        return self.commit(
            "feat(repo): [TASK-9] stable (#9)", files={"version.toml": f"stable = {str(value).lower()}\n"}
        )

    def run_publish(self, sha: str, main: str = "main", repo: str = "") -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.object(version.subprocess, "run") as run:
            run.side_effect = lambda cmd, **kw: REAL_RUN(cmd, **kw) if cmd[0] == "git" else mock.DEFAULT
            code = version.publish(sha, main, False, self.repo, repo)
            self.published = [c.args[0] for c in run.call_args_list if c.args[0][0] == "gh"]
            self.notes = [c.kwargs.get("input") for c in run.call_args_list if c.args[0][0] == "gh"]
        return code, out.getvalue()


class TestPlan(GitCase):
    def test_the_first_version_lists_only_what_merged_after_version_toml(self) -> None:
        self.start()
        tip = self.commit("fix(core): [TASK-3] a fix (#3)")
        tag, found, first = version.plan(tip, [], self.repo)
        self.assertEqual(tag, "v0.1.0")
        self.assertTrue(first)
        self.assertEqual([c.subject for c in found], ["fix(core): [TASK-3] a fix (#3)"])

    def test_the_first_version_is_due_even_when_nothing_ships(self) -> None:
        self.start()
        tip = self.commit("docs(state): [TASK-3] words (#3)")
        self.assertEqual(version.plan(tip, [], self.repo)[0], "v0.1.0")

    def test_commits_after_the_last_tag_decide(self) -> None:
        self.start()
        self.git("tag", "v0.1.0")
        self.commit("docs(state): [TASK-3] words (#3)")
        self.commit("ci(checks): [TASK-4] pin (#4)")
        self.assertIsNone(version.plan("HEAD", [], self.repo)[0])
        self.commit("fix(core): [TASK-5] repair (#5)")
        self.assertEqual(version.plan("HEAD", [], self.repo)[0], "v0.1.1")
        self.commit("feat(app): [TASK-6] more (#6)")
        self.assertEqual(version.plan("HEAD", [], self.repo)[0], "v0.2.0")

    def test_the_highest_tag_wins_and_other_tags_are_ignored(self) -> None:
        self.start()
        self.git("tag", "v0.1.0")
        self.git("tag", "v0.10.0")
        self.git("tag", "last-known-green")
        self.commit("fix(core): [TASK-5] repair (#5)")
        self.assertEqual(version.plan("HEAD", [], self.repo)[0], "v0.10.1")

    def test_subjects_replace_the_commits(self) -> None:
        self.start()
        self.git("tag", "v0.1.0")
        self.commit("fix(core): [TASK-5] repair (#5)")
        tag, found, _ = version.plan("HEAD", ["feat(app): [TASK-6] preview"], self.repo)
        self.assertEqual(tag, "v0.2.0")
        self.assertEqual(len(found), 1)

    def test_the_stable_flag_is_read_at_the_deployed_commit(self) -> None:
        self.start()
        self.git("tag", "v0.4.2")
        flip = self.set_stable(True)
        self.assertEqual(version.plan(flip, [], self.repo)[0], "v1.0.0")
        self.git("tag", "v1.0.0")
        later = self.commit("docs(state): [TASK-3] words (#3)")
        self.assertIsNone(version.plan(later, [], self.repo)[0])

    def test_before_the_flip_the_version_stays_0_x(self) -> None:
        self.start()
        self.git("tag", "v0.4.2")
        tip = self.commit("feat(app)!: [TASK-6] break (#6)")
        self.assertEqual(version.plan(tip, [], self.repo)[0], "v0.5.0")

    def test_without_version_toml_the_first_version_lists_nothing_and_stays_0_x(self) -> None:
        self.commit("feat(old): [TASK-1] a (#1)")
        tip = self.commit("feat(old): [TASK-2] b (#2)")
        tag, found, first = version.plan(tip, [], self.repo)
        self.assertEqual((tag, found, first), ("v0.1.0", [], True))
        self.git("tag", "v0.9.0")
        self.commit("feat(api)!: [TASK-3] break (#3)")
        self.assertEqual(version.plan("HEAD", [], self.repo)[0], "v0.10.0")

    def test_a_breaking_body_counts(self) -> None:
        self.start(stable=True)
        self.git("tag", "v1.0.0")
        self.commit("feat(api): [TASK-6] reshape (#6)", body="BREAKING CHANGE: a field is gone")
        self.assertEqual(version.plan("HEAD", [], self.repo)[0], "v2.0.0")


class TestPublish(GitCase):
    def test_publishes_the_next_version_at_the_deployed_commit(self) -> None:
        self.start()
        self.git("tag", "v0.1.0")
        sha = self.commit("feat(app): [TASK-6] more (#6)")
        code, out = self.run_publish(sha)
        self.assertEqual(code, 0)
        self.assertEqual(
            self.published,
            [
                [
                    "gh",
                    "release",
                    "create",
                    "v0.2.0",
                    "--target",
                    sha,
                    "--title",
                    "v0.2.0",
                    "--notes-file",
                    "-",
                ]
            ],
        )
        self.assertIn("- app: More (#6)", self.notes[0])

    def test_a_burst_of_merges_deployed_at_once_is_one_version(self) -> None:
        self.start()
        self.git("tag", "v0.1.0")
        self.commit("fix(core): [TASK-5] repair (#5)")
        self.commit("docs(state): [TASK-6] words (#6)")
        self.commit("feat(app): [TASK-7] more (#7)")
        sha = self.commit("fix(deps): update module x digest to abc1234 (#8)")
        code, _ = self.run_publish(sha, repo="brunolemosdl/forja")
        self.assertEqual(code, 0)
        self.assertEqual([c[3] for c in self.published], ["v0.2.0"])
        self.assertEqual(
            self.notes[0],
            "## v0.2.0\n\n### Added\n\n- app: More (#7)\n\n"
            "### Fixed\n\n- core: Repair (#5)\n- deps: Update module x digest to abc1234 (#8)\n\n"
            "Compare: https://github.com/brunolemosdl/forja/compare/v0.1.0...v0.2.0\n",
        )
        self.git("tag", "v0.2.0", sha)
        self.assertEqual(self.run_publish(sha)[0], 0)
        self.assertEqual(self.published, [])

    def test_a_deploy_of_docs_publishes_nothing(self) -> None:
        self.start()
        self.git("tag", "v0.1.0")
        sha = self.commit("docs(state): [TASK-3] words (#3)")
        self.assertEqual(self.run_publish(sha)[0], 0)
        self.assertEqual(self.published, [])

    def test_a_commit_a_tag_already_holds_is_skipped(self) -> None:
        self.start()
        older = self.commit("fix(core): [TASK-5] repair (#5)")
        newer = self.commit("feat(app): [TASK-6] more (#6)")
        self.git("tag", "v0.2.0", newer)
        code, out = self.run_publish(older)
        self.assertEqual(code, 0)
        self.assertIn("already in v0.2.0", out)
        self.assertEqual(self.published, [])

    def test_a_commit_off_main_is_refused(self) -> None:
        self.start()
        self.git("checkout", "-q", "-b", "side")
        side = self.commit("feat(app): [TASK-6] more (#6)")
        self.git("checkout", "-q", "main")
        self.commit("fix(core): [TASK-5] repair (#5)")
        code, out = self.run_publish(side)
        self.assertIn("not on the first-parent history", out)
        self.assertEqual(self.published, [])

    def test_a_tag_that_exists_without_holding_the_commit_fails(self) -> None:
        self.start()
        self.git("tag", "v0.1.0")
        self.git("checkout", "-q", "-b", "side")
        self.commit("feat(app): [TASK-6] other (#6)")
        self.git("tag", "v0.2.0")
        self.git("checkout", "-q", "main")
        sha = self.commit("feat(app): [TASK-7] more (#7)")
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code, _ = self.run_publish(sha)
        self.assertEqual(code, 1)
        self.assertIn("v0.2.0 already exists", err.getvalue())
        self.assertEqual(self.published, [])

    def test_a_short_or_odd_hash_is_refused(self) -> None:
        self.start()
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(version.publish("abc123", "main", False, self.repo), 1)
            self.assertEqual(version.publish("$(id)", "main", False, self.repo), 1)

    def test_dry_run_calls_nothing(self) -> None:
        self.start()
        sha = self.commit("feat(app): [TASK-6] more (#6)")
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch.object(version.subprocess, "run") as run:
            run.side_effect = lambda cmd, **kw: REAL_RUN(cmd, **kw) if cmd[0] == "git" else self.fail("gh")
            version.publish(sha, "main", True, self.repo)
        self.assertIn("would tag v0.1.0", out.getvalue())


class TestCommandLine(GitCase):
    def run_main(self, *argv: str) -> str:
        out = io.StringIO()
        cwd = os.getcwd()
        os.chdir(self.repo)
        self.addCleanup(os.chdir, cwd)
        with contextlib.redirect_stdout(out):
            self.assertEqual(version.main(list(argv)), 0)
        return out.getvalue()

    def test_next_and_notes_print_the_version_due_and_nothing_when_none_is(self) -> None:
        self.start()
        self.git("tag", "v0.1.0")
        self.commit("docs(state): [TASK-3] words (#3)")
        self.assertEqual(self.run_main("next"), "")
        self.assertEqual(self.run_main("notes"), "")
        self.commit("fix(core): [TASK-4] repair (#4)")
        self.assertEqual(self.run_main("next"), "v0.1.1\n")
        self.assertEqual(self.run_main("next", "--subject", "feat(app): [TASK-5] preview"), "v0.2.0\n")
        self.assertIn("- core: Repair (#4)", self.run_main("notes", "--repo", "o/r"))
        self.assertIn("compare/v0.1.0...v0.1.1", self.run_main("notes", "--repo", "o/r"))

    def test_publish_takes_only_a_full_hash_before_git_sees_it(self):
        self.start()
        for rev in ("HEAD", "main", "--all", "abc123", "$(id)"):
            err = io.StringIO()
            with contextlib.redirect_stderr(err), mock.patch.object(version, "git") as git:
                self.assertEqual(version.main(["publish", f"--rev={rev}", "--dry-run"]), 1, rev)
            git.assert_not_called()
            self.assertIn("not a full commit hash", err.getvalue())
        sha = self.git("rev-parse", "HEAD")
        self.assertIn("would tag v0.1.0", self.run_main("publish", "--rev", sha, "--main", "main", "--dry-run"))


if __name__ == "__main__":
    unittest.main()
