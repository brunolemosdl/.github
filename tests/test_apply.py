import importlib.util
import json
import pathlib
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).parent.parent
spec = importlib.util.spec_from_file_location("apply", ROOT / "scripts" / "apply.py")
apply = importlib.util.module_from_spec(spec)
spec.loader.exec_module(apply)
REPOS = {e["repo"]: e for e in json.loads((ROOT / "repos.json").read_text())["repos"]}
LABELS = json.loads((ROOT / "labels.json").read_text())


class FakeGitHub:
    """Answers the reads of apply.py for one repository that is already on the standard."""

    def __init__(self, rulesets: list[dict]):
        self.rulesets = rulesets
        self.writes: list[tuple[str, str, dict | None]] = []

    def __call__(self, method, path, body=None, ok404=False):
        if method != "GET":
            self.writes.append((method, path, body))
            return {}
        if path.endswith("/labels?per_page=100"):
            return LABELS
        if "/contents/" in path:
            return {}
        if path.endswith("/rulesets"):
            return [{"name": r["name"], "id": i} for i, r in enumerate(self.rulesets)]
        if "/rulesets/" in path:
            return self.rulesets[int(path.rsplit("/", 1)[1])]
        return dict(apply.SETTINGS)


class Versions(unittest.TestCase):
    """`"versions": "deploy"` adds the tag ruleset that keeps `v*` tags from moving or going."""

    def test_the_versions_ruleset_blocks_deleting_and_moving_a_version_tag_for_everyone(self):
        rs = apply.versions_ruleset()
        self.assertEqual((rs["name"], rs["target"], rs["enforcement"]), ("versions", "tag", "active"))
        self.assertEqual(rs["conditions"]["ref_name"]["include"], ["refs/tags/v*"])
        self.assertEqual(sorted(r["type"] for r in rs["rules"]), ["deletion", "update"])
        self.assertEqual(rs["bypass_actors"], [])

    def test_forja_and_arcaforge_version_after_the_deploy(self):
        self.assertEqual(REPOS["brunolemosdl/forja"].get("versions"), "deploy")
        self.assertEqual(REPOS["tenebris-forge/arcaforge"].get("versions"), "deploy")
        self.assertIn(apply.versions_ruleset(), apply.app_rulesets([], False))

    def test_the_dry_run_for_forja_would_add_the_versions_ruleset_and_change_nothing(self):
        entry = REPOS["brunolemosdl/forja"]
        main = apply.ruleset("standard", [apply.POLICY_CHECK, *entry["checks"]], False)
        fake = FakeGitHub([main])
        with mock.patch.object(apply, "gh", fake):
            self.assertEqual(apply.apply(entry, LABELS, False), ["ruleset + versions"])
        self.assertEqual(fake.writes, [])
        with mock.patch.object(apply, "gh", fake):
            apply.apply(entry, LABELS, True)
        self.assertEqual(fake.writes, [("POST", "repos/brunolemosdl/forja/rulesets", apply.versions_ruleset())])

    def test_a_repository_with_the_ruleset_in_place_is_up_to_date(self):
        entry = REPOS["brunolemosdl/forja"]
        main = apply.ruleset("standard", [apply.POLICY_CHECK, *entry["checks"]], False)
        with mock.patch.object(apply, "gh", FakeGitHub([main, apply.versions_ruleset()])):
            self.assertEqual(apply.apply(entry, LABELS, False), [])

    def test_a_versions_ruleset_on_other_tags_or_refs_is_brought_in_line(self):
        entry = REPOS["brunolemosdl/forja"]
        main = apply.ruleset("standard", [apply.POLICY_CHECK, *entry["checks"]], False)
        loose = apply.versions_ruleset() | {"conditions": {"ref_name": {"include": ["refs/tags/release-*"], "exclude": []}}}
        branch = apply.versions_ruleset() | {"target": "branch"}
        for wrong in (loose, branch):
            fake = FakeGitHub([main, wrong])
            with mock.patch.object(apply, "gh", fake):
                self.assertEqual(apply.apply(entry, LABELS, True), ["ruleset ~ versions"])
            self.assertEqual(fake.writes, [("PUT", "repos/brunolemosdl/forja/rulesets/1", apply.versions_ruleset())])

    def test_a_repository_that_does_not_deploy_gets_no_versions_ruleset(self):
        entry = REPOS["brunolemosdl/claude-config"]
        main = apply.ruleset("standard", [apply.POLICY_CHECK, *entry["checks"]], False)
        with mock.patch.object(apply, "gh", FakeGitHub([main])):
            self.assertEqual(apply.apply(entry, LABELS, False), [])


if __name__ == "__main__":
    unittest.main()
