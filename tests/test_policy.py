import importlib.util
import os
import pathlib
import subprocess
import tempfile
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location("policy", pathlib.Path(__file__).parent.parent / "scripts" / "policy.py")
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)
OWNER = "Bruno Lemos"


class Policy(unittest.TestCase):
    def test_branch(self):
        self.assertTrue(policy.BRANCH.match("feat/task-123/auth/password-reset"))
        for bad in ("feat/auth-password", "Feat/task-1/auth/x", "feat/task-1/auth/Reset", "feat/task-1/auth/reset_x"):
            self.assertFalse(policy.BRANCH.match(bad), bad)

    def test_header(self):
        self.assertEqual(policy.check_header("feat(auth): [TASK-123] add password reset functionality", "t", "123"), [])
        self.assertTrue(policy.check_header("feat: add reset", "t", None))
        self.assertTrue(policy.check_header("feat(auth): [TASK-9] add reset", "t", "123"))
        self.assertTrue(policy.check_header("feat(auth): [TASK-123] add reset.", "t", "123"))
        self.assertTrue(policy.check_header("feat(auth): [TASK-123] Add reset", "t", "123"))

    def test_message(self):
        good = "feat(auth): [TASK-1] add reset\n\n- Implement endpoint.\n- Add tests."
        self.assertEqual(policy.check_message("abc1234", good, OWNER, OWNER, "1"), [])
        self.assertEqual(policy.check_message("abc1234", "fix(ui): [TASK-1] fix a typo", OWNER, OWNER, "1"), [])
        self.assertTrue(policy.check_message("a", "feat(auth): [TASK-1] add\n- no blank line", OWNER, OWNER, "1"))
        self.assertTrue(policy.check_message("a", good + "\n\nCo-Authored-By: Someone <x@y>", OWNER, OWNER, "1"))
        self.assertTrue(policy.check_message("a", good, "someone else", OWNER, "1"))
        self.assertTrue(policy.check_message("a", "feat(auth): [TASK-1] add\n\n- Generated with Claude Code", OWNER, OWNER, "1"))
        self.assertEqual(policy.check_message("a", "feat(ci): [TASK-1] add\n\n- Run Claude Code in a container", OWNER, OWNER, "1"), [])

    def test_work_commit_header_is_free_but_author_and_trailers_are_checked(self):
        commit = policy.check_commit
        self.assertEqual(commit("a", "Merge branch 'main' into feat/task-1/a/b", OWNER, OWNER), [])
        self.assertEqual(commit("a", "wip: address the review " + "x" * 120, OWNER, OWNER), [])
        self.assertTrue(commit("a", "fix tests", "someone else", OWNER))
        self.assertTrue(commit("a", "fix tests\n\nCo-Authored-By: Someone <x@y>", OWNER, OWNER))
        self.assertTrue(commit("a", "fix tests\n\n- Generated with Claude Code", OWNER, OWNER))

    def test_merge_app_passes_only_on_a_merge_of_the_base(self):
        commit, app = policy.check_commit, "forja-merge[bot]"
        on_base = {"base2": True, "side2": False}.get
        merge = "Merge branch 'main' into feat/task-1/a/b"
        self.assertEqual(commit("a", merge, app, OWNER, ("head1", "base2"), on_base), [])
        # another bot, one parent, a second parent off the base, no parents known: refused
        self.assertTrue(commit("a", merge, "other[bot]", OWNER, ("head1", "base2"), on_base))
        self.assertTrue(commit("a", merge, app, OWNER, ("head1",), on_base))
        self.assertTrue(commit("a", merge, app, OWNER, ("head1", "side2"), on_base))
        self.assertTrue(commit("a", merge, app, OWNER, ("head1", "base2", "base2"), on_base))
        self.assertTrue(commit("a", merge, app, OWNER))
        # the trailer and tooling rules still apply to the merge
        self.assertTrue(commit("a", merge + "\n\nCo-Authored-By: Someone <x@y>", app, OWNER, ("head1", "base2"), on_base))
        self.assertTrue(commit("a", merge + "\n\n- Generated with Claude Code", app, OWNER, ("head1", "base2"), on_base))

    def test_added_lines(self):
        diff = "+++ b/README.md\n+a line — with a dash\n+++ b/app.py\n+key = 'ghp_" + "a" * 36 + "'\n+++ b/ok.md\n+fine, a comma"
        errs = policy.check_added(diff)
        self.assertEqual(len(errs), 2)
        self.assertTrue(any("em dash" in e for e in errs) and any("GitHub token" in e for e in errs))

    def test_closes_names_the_task_locally_or_across_the_organisation(self):
        closes = policy.check_closes
        self.assertEqual(closes("Closes #2022\n\nbody", "2022"), [])
        self.assertEqual(closes("Closes brunolemosdl/forja#2022", "2022"), [])
        self.assertEqual(closes("closes BrunoLemosDL/forja#2022\n\nbody", "2022"), [])
        self.assertEqual(closes("Closes #22\nCloses brunolemosdl/forja#2022", "2022"), [])
        self.assertEqual(closes("Closes #22\nCloses brunolemosdl/forja#2022", None), [])

    def test_closes_refuses_a_foreign_owner_a_missing_task_and_a_body_not_starting_with_closes(self):
        closes = policy.check_closes
        self.assertTrue(closes("Closes evil/x#2022", "2022"))
        self.assertTrue(closes("Closes #22\nCloses evil/x#2022", "2022"))
        self.assertTrue(closes("Closes #22", "2022"))
        self.assertTrue(closes("Closes brunolemosdl/forja#21\nCloses #22", "2022"))
        self.assertTrue(closes("Some words\n\nCloses #2022", "2022"))
        self.assertTrue(closes("", "2022"))
        # only the Closes lines at the top count
        self.assertTrue(closes("Closes #22\n<!-- Closes brunolemosdl/x#2022 -->", "2022"))
        self.assertTrue(closes("Closes #22\n> Closes #2022", "2022"))
        self.assertTrue(closes("Closes #22\n\n```\nCloses #2022\n```", "2022"))
        self.assertTrue(closes("Closes #22\n\nCloses #2022", "2022"))
        # ASCII keywords on one line
        self.assertTrue(closes("Clo\u017fes #2022", "2022"))
        self.assertTrue(closes("Closes\n#2022", "2022"))

    def test_closes_ignores_prose_below_the_closes_lines(self):
        body = "Closes #2022\n\nUpstream, vercel/next.js fixes vercel/next.js#123."
        self.assertEqual(policy.check_closes(body, "2022"), [])

    def test_release_flow(self):
        flow = policy.check_release_flow
        self.assertEqual(flow("feat/task-1/a/b", "staging", "feat(a): [TASK-1] b"), ("work", []))
        self.assertEqual(flow("staging", "main", "chore(release): v0.4.0"), ("promote", []))
        self.assertTrue(flow("staging", "main", "release v0.4.0")[1])
        self.assertTrue(flow("feat/task-1/a/b", "main", "feat(a): [TASK-1] b")[1])
        self.assertEqual(flow("fix/task-2/a/b", "main", "fix(a): [TASK-2] b"), ("hotfix", []))
        self.assertEqual(flow("release/v0.4.0", "staging", "chore(release): v0.4.0"), ("prepare", []))
        self.assertEqual(flow("main", "staging", "chore(release): merge v0.4.1 back into staging"), ("back-merge", []))
        self.assertTrue(flow("feat/task-1/a/b", "develop", "feat(a): [TASK-1] b")[1])
        self.assertEqual(policy.check_message("a", "chore(release): v0.4.0", OWNER, OWNER, "2"), [])
        self.assertTrue(policy.RELEASE.match("chore(release): v1.10.0"))
        self.assertFalse(policy.RELEASE.match("chore(release): v01.0.0"))


ADR = """# ADR-7: Keep one database

| Field | Value |
| --- | --- |
| Status | {status} |
| Date | 2026-12-01 |

## Decision

One Postgres for everything.
"""


class Adr(unittest.TestCase):
    """Decided ADRs are immutable: only Status and Superseded by change (ENGINEERING.md, section 6)."""

    path = "docs/adr/0007-keep-one-database.md"

    def test_a_proposed_adr_may_change_freely(self):
        for status in ("Proposed", "Draft (Bruno to decide)"):
            before = ADR.format(status=status)
            self.assertEqual(policy.check_adr(self.path, before, before.replace("One Postgres", "Two")), [])
            self.assertEqual(policy.check_adr(self.path, before, None), [])

    def test_a_decided_adr_changes_only_its_status_and_superseded_by_lines(self):
        for status in ("Accepted (Bruno, 2026-12-01)", "Approved", "Superseded by [ADR-9](0009-x.md)", "Rejected"):
            before = ADR.format(status=status)
            superseded = before.replace(f"| Status | {status} |", "| Status | Superseded by ADR-9 |").replace(
                "| Date | 2026-12-01 |", "| Date | 2026-12-01 |\n| Superseded by | In part by [ADR-9](0009-x.md) |\n"
            )
            self.assertEqual(policy.check_adr(self.path, before, superseded), [], status)

    def test_a_decided_adr_refuses_a_change_of_its_text(self):
        before = ADR.format(status="Accepted")
        errs = policy.check_adr(self.path, before, before.replace("One Postgres", "Two Postgres"))
        self.assertEqual(len(errs), 1)
        self.assertIn("write a new ADR that supersedes it", errs[0])
        self.assertTrue(policy.check_adr(self.path, before, before + "\n## Amendment 2026-12-18\n\nMore.\n"))
        self.assertTrue(policy.check_adr(self.path, before, before.replace("| Date | 2026-12-01 |", "| Date | 2026-12-18 |")))

    def test_a_status_line_in_the_body_is_text_like_any_other(self):
        before = ADR.format(status="Accepted")
        self.assertTrue(policy.check_adr(self.path, before, before + "\nStatus: anything a reader should now believe\n"))
        self.assertTrue(policy.check_adr(self.path, before, before + "\n| Superseded by | nothing, a new rule |\n"))

    def test_a_decided_adr_is_never_deleted_nor_reopened(self):
        before = ADR.format(status="Accepted")
        self.assertIn("never deleted or renamed", policy.check_adr(self.path, before, None)[0])
        self.assertIn("does not go back", policy.check_adr(self.path, before, ADR.format(status="Proposed"))[0])

    def test_the_status_line_forms(self):
        self.assertEqual(policy.adr_status(ADR.format(status="Accepted (Bruno)")), "Accepted (Bruno)")
        self.assertEqual(policy.adr_status("# ADR\n\nStatus: Approved\n"), "Approved")
        self.assertEqual(policy.adr_status("- **Status**: Proposed\n"), "Proposed")
        self.assertIsNone(policy.adr_status("# A note\n\nNo status here.\n"))

    def test_only_numbered_files_under_docs_adr_are_records(self):
        self.assertTrue(policy.ADR_PATH.search("docs/adr/0100-versions-after-the-deploy.md"))
        self.assertTrue(policy.ADR_PATH.search("services/x/docs/adr/0001-a.md"))
        self.assertFalse(policy.ADR_PATH.search("docs/adr/README.md"))
        self.assertFalse(policy.ADR_PATH.search("docs/adr/0001-a.txt"))


class Local(unittest.TestCase):
    """`policy.py --local`: the pre-push check on a throwaway repository, with no pull request."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.cwd = os.getcwd()
        os.chdir(self.tmp.name)
        env = {"GIT_AUTHOR_NAME": OWNER, "GIT_AUTHOR_EMAIL": "o@x", "GIT_COMMITTER_NAME": OWNER, "GIT_COMMITTER_EMAIL": "o@x"}
        self.env = mock.patch.dict(os.environ, env)
        self.env.start()
        self.git("init", "-q", "-b", "main")
        self.commit("README.md", "start\n", "docs(repo): [TASK-1] start")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def tearDown(self):
        self.env.stop()
        os.chdir(self.cwd)
        self.tmp.cleanup()

    def git(self, *args):
        subprocess.run(["git", *args], check=True, capture_output=True)

    def commit(self, path, text, message, author=None):
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        pathlib.Path(path).write_text(text)
        self.git("add", path)
        extra = ["--author", f"{author} <a@x>"] if author else []
        self.git("commit", "-q", "-m", message, *extra)

    def run_local(self):
        with mock.patch.object(policy, "local_pr", return_value=None):
            return policy.local_main(["policy.py", "--local"])

    def test_a_good_branch_passes(self):
        self.git("checkout", "-q", "-b", "feat/task-2/repo/add-x")
        self.commit("x.md", "a line, with a comma\n", "wip")
        self.assertEqual(self.run_local(), 0)

    def test_a_bad_branch_an_em_dash_and_a_trailer_fail(self):
        self.git("checkout", "-q", "-b", "my-branch")
        self.commit("x.md", "a line \u2014 with a dash\n", "wip\n\nCo-Authored-By: Someone <x@y>")
        self.assertEqual(self.run_local(), 1)

    def merge_by(self, author, other):
        """Merge `other` into the work branch, authored by `author`."""
        env = {"GIT_AUTHOR_NAME": author, "GIT_COMMITTER_NAME": author}
        with mock.patch.dict(os.environ, env):
            self.git("merge", "-q", "--no-ff", "-m", f"Merge branch '{other}' into feat/task-2/repo/add-x", other)

    def update_branch_setup(self):
        """A work branch with one commit, and a main that moved on (the fetched origin/main)."""
        self.git("checkout", "-q", "-b", "feat/task-2/repo/add-x")
        self.commit("x.md", "a line, with a comma\n", "wip")
        self.git("checkout", "-q", "main")
        self.commit("y.md", "base moved on\n", "docs(repo): [TASK-1] move on")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "-q", "feat/task-2/repo/add-x")

    def test_the_merge_app_merging_the_base_passes(self):
        self.update_branch_setup()
        self.merge_by("forja-merge[bot]", "main")
        self.assertEqual(self.run_local(), 0)

    def test_another_bot_merging_the_base_fails(self):
        self.update_branch_setup()
        self.merge_by("other[bot]", "main")
        self.assertEqual(self.run_local(), 1)

    def test_the_merge_app_merging_something_off_the_base_fails(self):
        self.update_branch_setup()
        self.git("checkout", "-q", "-b", "side", "main~1")
        self.commit("z.md", "side work\n", "wip")
        self.git("checkout", "-q", "feat/task-2/repo/add-x")
        self.merge_by("forja-merge[bot]", "side")
        self.assertEqual(self.run_local(), 1)

    def test_a_plain_commit_by_the_merge_app_fails(self):
        self.git("checkout", "-q", "-b", "feat/task-2/repo/add-x")
        self.commit("x.md", "a line, with a comma\n", "wip", author="forja-merge[bot]")
        self.assertEqual(self.run_local(), 1)

    def test_an_edit_of_an_accepted_adr_fails_and_a_new_adr_passes(self):
        adr = "docs/adr/0007-keep-one-database.md"
        self.git("checkout", "-q", "main")
        self.commit(adr, ADR.format(status="Accepted"), "docs(adr): [TASK-1] keep one database")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "-q", "-b", "docs/task-2/adr/supersede")
        self.commit("docs/adr/0009-two-databases.md", ADR.format(status="Proposed"), "wip")
        text = ADR.format(status="Superseded by [ADR-9](0009-two-databases.md)")
        self.commit(adr, text, "wip")
        self.assertEqual(self.run_local(), 0)
        self.commit(adr, text.replace("One Postgres", "Two"), "wip")
        self.assertEqual(self.run_local(), 1)
        self.assertEqual(len(policy.check_adrs("origin/main", "HEAD")), 1)

    def test_main_is_not_checked(self):
        self.assertEqual(self.run_local(), 0)


if __name__ == "__main__":
    unittest.main()
