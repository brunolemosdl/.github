import contextlib
import importlib.util
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

spec = importlib.util.spec_from_file_location("policy", pathlib.Path(__file__).parent.parent / "scripts" / "policy.py")
policy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policy)
OWNER = "Bruno Lemos"
FORJA = "brunolemosdl/forja"
BUILDER, AGENT, MERGER = "forja-builder[bot]", "forja-agent[bot]", "forja-merge[bot]"
# everything that is not exactly Forja, an unread repository included
OTHERS = (
    "tenebris-forge/arcaforge",
    "brunolemosdl/.github",
    "brunolemosdl/forja-platform",
    "someone/forja",
    "Brunolemosdl/Forja",
    "",
)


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


class PipelineRules(unittest.TestCase):
    """Who may author what (ADR-121 of brunolemosdl/forja)."""

    def test_who_may_author_in_forja(self):
        self.assertEqual(policy.commit_authors(FORJA, BUILDER), ((BUILDER,), (MERGER, AGENT)))
        for opener in (OWNER, "brunolemosdl", AGENT, MERGER, "forja-builder", "other[bot]", ""):
            self.assertEqual(policy.commit_authors(FORJA, opener), ((), (MERGER, AGENT)), opener)

    def test_no_other_repository_has_the_exception(self):
        for repo in OTHERS:
            for opener in (BUILDER, AGENT, OWNER):
                self.assertEqual(policy.commit_authors(repo, opener), ((), (MERGER,)), (repo, opener))
                self.assertFalse(policy.may_refer(repo, opener, "revert/task-2/repo/abc"), (repo, opener))

    def test_who_may_refer(self):
        refer = policy.may_refer
        self.assertTrue(refer(FORJA, BUILDER, "fix/task-2/repo/x"))
        self.assertTrue(refer(FORJA, AGENT, "revert/task-2/repo/abc"))
        self.assertFalse(refer(FORJA, AGENT, "fix/task-2/repo/x"))
        self.assertFalse(refer(FORJA, AGENT, "fix/task-2/revert/x"))
        for opener in ("brunolemosdl", MERGER, "forja-builder", ""):
            self.assertFalse(refer(FORJA, opener, "revert/task-2/repo/abc"), opener)

    def test_the_agent_app_passes_only_on_a_merge_of_the_base(self):
        on_base = {"base2": True, "side2": False}.get
        merge = "Merge branch 'main' into feat/task-1/a/b"

        def commit(parents, known=on_base, message=merge):
            return policy.check_commit("a", message, AGENT, OWNER, parents, known, (), (MERGER, AGENT))

        self.assertEqual(commit(("head1", "base2")), [])
        self.assertTrue(commit(("head1",)))
        self.assertTrue(commit(("head1", "side2")))
        self.assertTrue(commit(("head1", "base2", "base2")))
        self.assertTrue(commit(()))
        self.assertTrue(commit(("head1", "base2"), None))
        self.assertTrue(commit(("head1", "unknown")))
        self.assertTrue(commit(("head1", "base2"), message=merge + "\n\n- Generated with Claude Code"))

    def test_an_app_of_authors_still_leaves_no_trace(self):
        def commit(message, author=BUILDER):
            return policy.check_commit("a", message, author, OWNER, ("head1",), None, (BUILDER,))

        self.assertEqual(commit("fix it"), [])
        self.assertTrue(commit("fix it\n\nCo-Authored-By: Someone <x@y>"))
        self.assertTrue(commit("fix it\n\n- Generated with Claude Code"))
        self.assertTrue(commit("fix it", "other[bot]"))
        self.assertTrue(commit("fix it", "forja-builder"))

    def test_refs_passes_only_where_allowed_and_matches_the_task(self):
        closes = policy.check_closes
        self.assertEqual(closes("Refs #2022\n\nbody", "2022", True), [])
        self.assertEqual(closes("refs #2022", "2022", True), [])
        self.assertEqual(closes("Refs #22\nRefs #2022", "2022", True), [])
        self.assertTrue(closes("Refs #2022", "2022"))
        self.assertTrue(closes("Refs #22", "2022", True))
        self.assertTrue(closes("Refs #2022", None, True))
        # only the Refs lines at the top count, each whole and naming a local issue
        for bad in (
            "Refs #22\n\nRefs #2022",
            "Refs #22\nCloses #2022",
            "Some words\n\nRefs #2022",
            "Refs #2022 and more",
            "Refs brunolemosdl/forja#2022",
            "Refs evil/x#2022",
            "Refs\n#2022",
            "Ref #2022",
            "Refs: #2022",
            "",
        ):
            self.assertTrue(closes(bad, "2022", True), bad)

    def test_closes_still_passes_where_refs_may(self):
        self.assertEqual(policy.check_closes("Closes #2022", "2022", True), [])
        self.assertTrue(policy.check_closes("Closes #22\nRefs #2022", "2022", True))

    def test_the_app_login_as_gh_writes_it(self):
        for given, read in (("app/forja-builder", BUILDER), ("brunolemosdl", "brunolemosdl")):
            out = subprocess.CompletedProcess([], 0, stdout=json.dumps({"title": "t", "body": "b", "author": {"login": given}}))
            with mock.patch.object(policy.subprocess, "run", return_value=out):
                self.assertEqual(policy.local_pr("x")["login"], read)


class Repo(unittest.TestCase):
    """A throwaway repository with one commit on main, fetched as `origin/main`."""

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

    def merge_by(self, author, other, branch="feat/task-2/repo/add-x"):
        """Merge `other` into the work branch, authored by `author`."""
        env = {"GIT_AUTHOR_NAME": author, "GIT_COMMITTER_NAME": author}
        with mock.patch.dict(os.environ, env):
            self.git("merge", "-q", "--no-ff", "-m", f"Merge branch '{other}' into {branch}", other)

    def update_branch_setup(self):
        """A work branch with one commit, and a main that moved on (the fetched origin/main)."""
        self.git("checkout", "-q", "-b", "feat/task-2/repo/add-x")
        self.commit("x.md", "a line, with a comma\n", "wip")
        self.git("checkout", "-q", "main")
        self.commit("y.md", "base moved on\n", "docs(repo): [TASK-1] move on")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("checkout", "-q", "feat/task-2/repo/add-x")


class Event(Repo):
    """The check as CI runs it, from the pull request event."""

    title = "fix(repo): [TASK-2] add x"

    def run_event(self, repo, opener, branch="fix/task-2/repo/add-x", body="Closes #2"):
        head = subprocess.run(["git", "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        base = {"ref": "main", "sha": "origin/main"}
        if repo:
            base["repo"] = {"full_name": repo}
        event = {"pull_request": {
            "head": {"ref": branch, "sha": head}, "base": base,
            "title": self.title, "body": body, "user": {"login": opener},
        }}
        path = pathlib.Path(".git", "event.json")
        path.write_text(json.dumps(event))
        out = io.StringIO()
        env = {"GITHUB_EVENT_PATH": str(path), "OWNER_NAME": OWNER, "RELEASE_FLOW": "false"}
        argv = mock.patch.object(sys, "argv", ["policy.py"])
        with mock.patch.dict(os.environ, env), argv, contextlib.redirect_stdout(out):
            code = policy.main()
        return code, out.getvalue()

    def work(self, author=None):
        self.git("checkout", "-q", "-b", "work")
        self.commit("x.md", "a line, with a comma\n", "wip", author=author)

    def test_a_builder_commit_passes_only_in_a_forja_pull_request_it_opened(self):
        self.work(author=BUILDER)
        self.assertEqual(self.run_event(FORJA, BUILDER)[0], 0)
        for opener in ("brunolemosdl", AGENT, MERGER, "other[bot]"):
            code, out = self.run_event(FORJA, opener)
            self.assertEqual(code, 1, opener)
            self.assertIn(f"author is '{BUILDER}', expected '{OWNER}'", out)
        for repo in OTHERS:
            code, out = self.run_event(repo, BUILDER)
            self.assertEqual(code, 1, repo)
            self.assertIn(f"author is '{BUILDER}', expected '{OWNER}'", out)

    def test_an_agent_merge_of_the_base_passes_only_in_forja(self):
        self.update_branch_setup()
        self.merge_by(AGENT, "main")
        for opener in ("brunolemosdl", BUILDER):
            self.assertEqual(self.run_event(FORJA, opener)[0], 0, opener)
        for repo in OTHERS:
            code, out = self.run_event(repo, "brunolemosdl")
            self.assertEqual(code, 1, repo)
            self.assertIn(f"author is '{AGENT}', expected '{OWNER}'", out)

    def test_an_agent_commit_that_is_no_merge_fails_even_in_a_pull_request_it_opened(self):
        self.work(author=AGENT)
        self.assertEqual(self.run_event(FORJA, AGENT, "revert/task-2/repo/abc")[0], 1)

    def test_an_agent_merge_of_something_off_the_base_fails(self):
        self.update_branch_setup()
        self.git("checkout", "-q", "-b", "side", "main~1")
        self.commit("z.md", "side work\n", "wip")
        self.git("checkout", "-q", "feat/task-2/repo/add-x")
        self.merge_by(AGENT, "side")
        self.assertEqual(self.run_event(FORJA, "brunolemosdl")[0], 1)

    def test_the_merge_app_keeps_its_merge_of_the_base_everywhere(self):
        self.update_branch_setup()
        self.merge_by(MERGER, "main")
        for repo in (FORJA, *OTHERS):
            self.assertEqual(self.run_event(repo, "brunolemosdl")[0], 0, repo)

    def test_refs_passes_for_the_pipeline_and_the_revert_routine_of_forja_only(self):
        self.work()
        fix, revert = "fix/task-2/repo/add-x", "revert/task-2/repo/abc"
        self.assertEqual(self.run_event(FORJA, BUILDER, fix, "Refs #2")[0], 0)
        self.assertEqual(self.run_event(FORJA, AGENT, revert, "Refs #2")[0], 0)
        self.assertEqual(self.run_event(FORJA, BUILDER, fix, "Refs #3")[0], 1)
        self.assertEqual(self.run_event(FORJA, AGENT, revert, "Refs #3")[0], 1)
        for repo, opener, branch in (
            (FORJA, AGENT, fix),
            (FORJA, "brunolemosdl", fix),
            (FORJA, "brunolemosdl", revert),
            *((repo, BUILDER, fix) for repo in OTHERS),
            *((repo, AGENT, revert) for repo in OTHERS),
        ):
            code, out = self.run_event(repo, opener, branch, "Refs #2")
            self.assertEqual(code, 1, (repo, opener, branch))
            self.assertIn("body: start with `Closes #<issue>`", out)

    def test_other_repositories_answer_as_before(self):
        """The whole output, whoever opened the pull request: a good one passes, and each thing
        the pipeline may do in Forja is refused with the message it always had."""
        self.work()
        passes = (0, "the pull request follows the standard\n")
        refused = (1, "::error::body: start with `Closes #<issue>` or `Closes brunolemosdl/<repo>#<issue>`\n1 problem(s)\n")
        exempt = (0, "renovate/all: exempt from the standard (dependency updates)\n")
        for repo in OTHERS:
            for opener in ("brunolemosdl", BUILDER, AGENT):
                self.assertEqual(self.run_event(repo, opener), passes, (repo, opener))
                self.assertEqual(self.run_event(repo, opener, body="Refs #2"), refused, (repo, opener))
                self.assertEqual(self.run_event(repo, opener, "renovate/all"), exempt, (repo, opener))

    def test_the_pipeline_apps_are_not_exempt_by_a_branch_name(self):
        self.work(author="someone else")
        for branch in ("renovate/all", "dependabot/pip"):
            for opener in (BUILDER, AGENT):
                self.assertEqual(self.run_event(FORJA, opener, branch)[0], 1, (opener, branch))
            self.assertEqual(self.run_event(FORJA, "brunolemosdl", branch)[0], 0, branch)
            self.assertEqual(self.run_event(FORJA, "renovate[bot]", branch)[0], 0, branch)


class Local(Repo):
    """`policy.py --local`: the pre-push check on a throwaway repository, with no pull request."""

    def run_local(self, pr=None):
        with mock.patch.object(policy, "local_pr", return_value=pr):
            return policy.local_main(["policy.py", "--local"])

    def test_the_repository_is_read_from_origin(self):
        self.assertEqual(policy.local_repo(), "")
        self.git("remote", "add", "origin", "git@github.com:brunolemosdl/forja.git")
        for url, repo in (
            ("git@github.com:brunolemosdl/forja.git", FORJA),
            ("ssh://git@github.com/brunolemosdl/forja.git", FORJA),
            ("https://github.com/brunolemosdl/forja", FORJA),
            ("https://github.com/brunolemosdl/.github.git", "brunolemosdl/.github"),
            ("https://example.com/github.com/brunolemosdl/forja", ""),
            ("git@example.com:brunolemosdl/forja.git", ""),
            ("/srv/brunolemosdl/forja", ""),
        ):
            self.git("remote", "set-url", "origin", url)
            self.assertEqual(policy.local_repo(), repo, url)

    def test_the_agent_app_merging_the_base_passes_in_forja_only(self):
        self.update_branch_setup()
        self.merge_by(AGENT, "main")
        self.assertEqual(self.run_local(), 1)
        self.git("remote", "add", "origin", "git@github.com:brunolemosdl/forja.git")
        self.assertEqual(self.run_local(), 0)

    def test_a_builder_commit_and_refs_pass_only_with_its_pull_request_in_forja(self):
        self.git("checkout", "-q", "-b", "fix/task-2/repo/add-x")
        self.commit("x.md", "a line, with a comma\n", "wip", author=BUILDER)
        self.git("remote", "add", "origin", "git@github.com:brunolemosdl/forja.git")
        pr = {"title": "fix(repo): [TASK-2] add x", "body": "Refs #2", "login": BUILDER}
        self.assertEqual(self.run_local(pr), 0)
        self.assertEqual(self.run_local(), 1)
        self.assertEqual(self.run_local({**pr, "login": "brunolemosdl"}), 1)
        self.git("remote", "set-url", "origin", "git@github.com:tenebris-forge/arcaforge.git")
        self.assertEqual(self.run_local(pr), 1)

    def test_a_good_branch_passes(self):
        self.git("checkout", "-q", "-b", "feat/task-2/repo/add-x")
        self.commit("x.md", "a line, with a comma\n", "wip")
        self.assertEqual(self.run_local(), 0)

    def test_a_bad_branch_an_em_dash_and_a_trailer_fail(self):
        self.git("checkout", "-q", "-b", "my-branch")
        self.commit("x.md", "a line \u2014 with a dash\n", "wip\n\nCo-Authored-By: Someone <x@y>")
        self.assertEqual(self.run_local(), 1)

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
