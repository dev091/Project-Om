"""The written report and the printed report must be the same bytes.

The first scheduled run of the daily cycle failed — run 36132018712,
2026-09-25T11:55:30Z — and the diff was one line:

    @@ -29,3 +29,4 @@
      - chemistry_molecular: CLM:WAT:ENTHALPY:v1 has no substantive support
    +

The cycle worked. The report was correct. `print(report)` appends a newline
and `Path.write_text(report)` does not, so the workflow's "verify the run was
deterministic" step compared two output paths and found them one byte apart.

**That step was not testing determinism.** It ran `--write` once and stdout
once and diffed the two, which are different code paths. Real
non-determinism in the written path would never have been exercised twice.
So there are two defects here, and the second is the one worth fixing:

  1. the two paths disagreed by a trailing newline
  2. the check that was supposed to catch non-determinism was comparing
     unlike things, and fired on a formatting difference instead

These tests pin both properties in the suite, where they are caught before a
scheduled run rather than by one.
"""

import io
import contextlib
import json
import tempfile
import unittest
from pathlib import Path

from src.trimurti.autonomy import DailyRunner, main

DATE = "2026-09-25"


class RunnerTestCase(unittest.TestCase):
    """A charter root with the three files the runner reads."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        source = Path("research/autonomy")
        for name in ("run.json", "evidence.json", "charters.json"):
            (self.root / name).write_text(
                (source / name).read_text(encoding="utf-8"), encoding="utf-8"
            )
        self.addCleanup(self._tmp.cleanup)


class TheSameRunTwiceIsTheSameBytesTests(RunnerTestCase):
    """This is the determinism property. One path, run twice."""

    def test_two_runs_of_the_generator_are_byte_identical(self):
        first = DailyRunner(self.root).run_once(DATE)
        second = DailyRunner(self.root).run_once(DATE)
        self.assertEqual(first, second)

    def test_a_different_date_gives_a_different_report(self):
        """Otherwise the equality above would pass on a constant."""
        self.assertNotEqual(
            DailyRunner(self.root).run_once(DATE),
            DailyRunner(self.root).run_once("2026-09-26"),
        )


class TheWrittenFileMatchesWhatIsPrintedTests(RunnerTestCase):
    """The defect that failed run 36132018712."""

    def test_the_written_bytes_equal_the_printed_bytes(self):
        runner = DailyRunner(self.root)
        report = runner.run_once(DATE)
        path = runner.write(DATE, report)

        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            main([DATE, "--root", str(self.root)])

        self.assertEqual(
            path.read_text(encoding="utf-8"),
            printed.getvalue(),
            "the written report and the printed report differ; this is "
            "exactly what broke the first scheduled run",
        )

    def test_the_written_file_ends_with_exactly_one_newline(self):
        runner = DailyRunner(self.root)
        text = runner.write(DATE, runner.run_once(DATE)).read_text(encoding="utf-8")
        self.assertTrue(text.endswith("\n"))
        self.assertFalse(text.endswith("\n\n"))

    def test_the_journal_is_still_append_only(self):
        runner = DailyRunner(self.root)
        report = runner.run_once(DATE)
        runner.write(DATE, report)
        with self.assertRaises(FileExistsError) as caught:
            runner.write(DATE, report)
        self.assertIn("append-only", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
