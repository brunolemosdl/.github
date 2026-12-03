import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("changelog", pathlib.Path(__file__).parent.parent / "scripts" / "changelog.py")
changelog = importlib.util.module_from_spec(spec)
spec.loader.exec_module(changelog)


class Changelog(unittest.TestCase):
    def test_titles_people_notice_become_lines_by_section(self):
        out = changelog.entries([
            "feat(chat): [TASK-620] ask whether a missing capability is worth building (#696)",
            "fix(app): [TASK-12] keep the agenda on the right day (#20)",
            "docs(adr): [TASK-3] record a decision (#21)",
            "refactor(core): [TASK-4] split the store (#22)",
            "feat(api)!: [TASK-5] drop the old route (#23)",
            "Merge branch 'main'",
        ], "o/r")
        self.assertEqual(out["Added"], ["- chat: Ask whether a missing capability is worth building "
                                        "([#620](https://github.com/o/r/issues/620), [#696](https://github.com/o/r/pull/696))"])
        self.assertEqual(len(out["Fixed"]), 1)
        self.assertEqual(len(out["Changed"]), 1)
        self.assertEqual(sum(len(v) for v in out.values()), 3)

    def test_a_release_section_carries_version_and_date(self):
        text = changelog.render(changelog.entries(["fix(ui): [TASK-1] align the menu (#2)"], None), "0.4.0", "2026-12-03")
        self.assertTrue(text.startswith("## [0.4.0] - 2026-12-03\n\n### Fixed\n\n- ui: Align the menu (#1, #2)"))


if __name__ == "__main__":
    unittest.main()
