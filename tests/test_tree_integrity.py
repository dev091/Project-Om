"""The import and schema gate, verified on every run instead of by hand.

`validation/phase1-status.md` carried "no unresolved import/schema failures"
as a gate ticked against a commit hash. It was recorded against `9aae8a45`,
then `fa24cc16`, and went stale the moment anything was pushed on top -- a
ticked gate that stopped being true, which is worse than an open one because
nothing prompts a reader to re-check something already green.

A gate about the state of the tree should be checked by the tree. This is
that check. It cannot go stale, because it runs against whatever is there.

CI-green stays a hand-recorded citation, because it is a fact about a
GitHub run rather than about the source, and no test can observe it.
"""

import importlib
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv"}


def tracked(pattern):
    for path in sorted(ROOT.rglob(pattern)):
        if SKIP_DIRS & set(path.parts):
            continue
        yield path


class EveryModuleImportsTests(unittest.TestCase):
    def test_every_module_under_src_imports_cleanly(self):
        """A module that cannot be imported cannot be reviewed or tested."""
        checked = 0
        for path in tracked("*.py"):
            if path.parts[len(ROOT.parts)] != "src" or path.name == "__init__.py":
                continue
            # `.parts`, not `str(...).replace("/", ".")`: on Windows the
            # separator is `\`, the replace did nothing, and all 46 modules
            # "failed to import" as `src\brahma\core` -- a gate reporting its
            # own path handling as 46 import failures.
            name = ".".join(path.relative_to(ROOT).with_suffix("").parts)
            checked += 1
            with self.subTest(module=name):
                try:
                    importlib.import_module(name)
                except Exception as exc:  # noqa: BLE001 - the failure is the finding
                    self.fail(f"{name}: {type(exc).__name__}: {exc}")
        self.assertGreater(checked, 30, "the sweep found suspiciously few modules")


class EveryDataFileParsesTests(unittest.TestCase):
    def test_every_tracked_json_parses(self):
        checked = 0
        for path in tracked("*.json"):
            checked += 1
            with self.subTest(path=str(path.relative_to(ROOT))):
                try:
                    json.loads(path.read_text(encoding="utf-8"))
                except Exception as exc:  # noqa: BLE001
                    self.fail(f"{type(exc).__name__}: {exc}")
        self.assertGreater(checked, 5, "the sweep found suspiciously few files")

    def test_every_tracked_yaml_parses(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("pyyaml is not installed in this environment")
        checked = 0
        for pattern in ("*.yml", "*.yaml"):
            for path in tracked(pattern):
                checked += 1
                with self.subTest(path=str(path.relative_to(ROOT))):
                    try:
                        yaml.safe_load(path.read_text(encoding="utf-8"))
                    except Exception as exc:  # noqa: BLE001
                        self.fail(f"{type(exc).__name__}: {exc}")
        self.assertGreater(checked, 2, "the sweep found suspiciously few files")


class TheGateDocumentIsHonestTests(unittest.TestCase):
    """The status file must not claim more gates pass than it lists."""

    def status(self):
        return (ROOT / "validation/phase1-status.md").read_text(encoding="utf-8")

    def test_the_summary_count_matches_the_checkboxes(self):
        """The summary said "all seven exit gates" long after there were
        twelve. A summary that does not move when its list does is the same
        stale-claim failure as a gate pinned to an abandoned commit."""
        text = self.status()
        passed = text.count("\n- [x]")
        partial = text.count("\n- [~]")
        open_ = text.count("\n- [ ]")
        total = passed + partial + open_
        # Partials count in the denominator. The first attempt at this
        # assertion left them out, so a `[~]` item read as though it did not
        # exist -- the same failure in miniature as the summary it checks.
        # Case-insensitive: the summary opens a bold sentence, so the count
        # is capitalised there and lowercase in the prose that follows.
        self.assertIn(
            f"{self.spell(passed)} of {self.spell(total)}", text.lower()
        )

    def test_phase_one_is_not_claimed_complete_while_a_gate_is_open(self):
        text = self.status()
        if "\n- [ ]" in text:
            lowered = text.lower()
            self.assertNotIn("phase 1 is complete", lowered)
            self.assertNotIn("phase 1 complete", lowered)

    @staticmethod
    def spell(n):
        words = {
            1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six",
            7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven",
            12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen",
        }
        return words.get(n, str(n))


if __name__ == "__main__":
    unittest.main()
