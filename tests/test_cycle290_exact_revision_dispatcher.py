import unittest
from pathlib import Path

from scripts.validate_cycle290_dispatcher import validate_text


WORKFLOW = Path(".github/workflows/cycle290-exact-revision-dispatch.yml")


class ExactRevisionDispatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")

    def test_committed_workflow_passes_contract(self):
        self.assertEqual(validate_text(self.text), [])

    def test_attack_matrix_fails_closed(self):
        attacks = {
            "absent-trigger": self.text.replace("workflow_dispatch:", "schedule:", 1),
            "optional-input": self.text.replace("required: true", "required: false", 1),
            "short-sha": self.text.replace("{40}", "{7}", 1),
            "mixed-case-sha": self.text.replace("[0-9a-f]", "[0-9A-Fa-f]", 1),
            "branch-fetch": self.text.replace('"$CANDIDATE_REVISION"', '"main"', 1),
            "unsafe-interpolation": self.text.replace(
                'test "$resolved_head" = "$CANDIDATE_REVISION"',
                'echo "${{ inputs.candidate_revision }}"',
                1,
            ),
            "write-permission": self.text.replace("contents: read", "contents: write", 1),
            "missing-head-equality": self.text.replace(
                'test "$resolved_head" = "$CANDIDATE_REVISION"', "true"
            ),
            "missing-readiness": self.text.replace(
                "research/operations/readiness/by-revision/", "readiness-disabled/", 1
            ),
            "missing-workflow-identity": self.text.replace("execution_workflow", "workflow_ignored"),
            "cancel-in-progress": self.text.replace("cancel-in-progress: false", "cancel-in-progress: true", 1),
            "artifact-omission": self.text.replace("actions/upload-artifact@v4", "actions/checkout@v4"),
        }
        for name, attacked in attacks.items():
            with self.subTest(name=name):
                self.assertTrue(validate_text(attacked), name)


if __name__ == "__main__":
    unittest.main()
