import json
import unittest
from pathlib import Path

from scripts.validate_cycle291_dispatcher import validate_text


WORKFLOW = Path(".github/workflows/cycle291-exact-revision-dispatch.yml")
LEDGER = Path("validation/cycle291-dispatcher-attack-ledger.json")


def mutate(text, old, new, count=1):
    attacked = text.replace(old, new, count)
    if attacked == text:
        raise AssertionError(f"mutation source not found: {old!r}")
    return attacked


class ExactRevisionDispatcherTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = WORKFLOW.read_text(encoding="utf-8")
        cls.ledger = json.loads(LEDGER.read_text(encoding="utf-8"))

    def test_committed_workflow_passes_semantic_contract(self):
        self.assertEqual(validate_text(self.text), [])

    def test_nineteen_case_attack_matrix_fails_closed(self):
        attacks = {
            "absent-trigger": mutate(self.text, "workflow_dispatch:", "schedule:", 1),
            "optional-input": mutate(self.text, "required: true", "required: false", 1),
            "short-sha": mutate(
                self.text,
                '[[ "$CANDIDATE_REVISION" =~ ^[0-9a-f]{40}$ ]]',
                '[[ "$CANDIDATE_REVISION" =~ ^[0-9a-f]{7}$ ]]',
                1,
            ),
            "mixed-case-sha": mutate(
                self.text,
                '[[ "$CANDIDATE_REVISION" =~ ^[0-9a-f]{40}$ ]]',
                '[[ "$CANDIDATE_REVISION" =~ ^[0-9A-Fa-f]{40}$ ]]',
                1,
            ),
            "branch-fetch": mutate(
                self.text,
                'git fetch --no-tags --depth=1 origin "$CANDIDATE_REVISION"',
                'git fetch --no-tags --depth=1 origin "main"',
            ),
            "unsafe-interpolation": mutate(
                self.text,
                'printf \'%s\\n\' "$CANDIDATE_REVISION" > "$EVIDENCE/requested-revision.txt"',
                'echo "${{ inputs.candidate_revision }}" > "$EVIDENCE/requested-revision.txt"',
            ),
            "write-permission": mutate(self.text, "contents: read", "contents: write", 1),
            "missing-candidate-head-equality": mutate(
                self.text,
                'test "$resolved_head" = "$CANDIDATE_REVISION"',
                'echo "$resolved_head"',
                1,
            ),
            "missing-readiness": mutate(
                self.text,
                "research/operations/readiness/by-revision/",
                "readiness-disabled/",
                1,
            ),
            "missing-workflow-identity": mutate(
                self.text, "execution_workflow", "workflow_ignored", -1
            ),
            "cancel-in-progress": mutate(
                self.text, "cancel-in-progress: false", "cancel-in-progress: true", 1
            ),
            "artifact-omission": mutate(
                self.text, "uses: actions/upload-artifact@v4", "uses: actions/checkout@v4", 1
            ),
            "commented-head-equalities": mutate(
                self.text,
                '          test "$resolved_head" = "$CANDIDATE_REVISION"',
                '          # test "$resolved_head" = "$CANDIDATE_REVISION"',
            ),
            "commented-remote-head-proof": mutate(
                self.text,
                "          git ls-remote --exit-code --heads origin | awk -v sha=\"$CANDIDATE_REVISION\" '$1 == sha { found=1 } END { exit !found }'",
                "          # git ls-remote --exit-code --heads origin | awk -v sha=\"$CANDIDATE_REVISION\" '$1 == sha { found=1 } END { exit !found }'",
                1,
            ),
            "commented-credential-scrub": mutate(
                self.text,
                "          git config --local --unset-all http.https://github.com/.extraheader",
                "          # git config --local --unset-all http.https://github.com/.extraheader",
                1,
            ),
            "job-level-write-permission": mutate(
                self.text,
                "  exact-revision-evidence:\n    runs-on:",
                "  exact-revision-evidence:\n    permissions:\n      packages: write\n    runs-on:",
                1,
            ),
            "masked-authority-command": mutate(
                self.text, "          python - <<'PY'", "          python - <<'PY' || true", 1
            ),
            "commented-artifact-control": mutate(
                self.text,
                "          if-no-files-found: error",
                "          # if-no-files-found: error",
                1,
            ),
            "dead-comment-concurrency": mutate(
                self.text,
                "  group: cycle291-exact-revision-${{ inputs.candidate_revision }}",
                "  # group: cycle291-exact-revision-${{ inputs.candidate_revision }}\n  group: cycle291-global",
                1,
            ),
        }
        self.assertEqual(len(attacks), 19)
        self.assertEqual(set(attacks), set(self.ledger["cases"]))
        false_accepts = []
        for name, attacked in attacks.items():
            with self.subTest(name=name):
                if not validate_text(attacked):
                    false_accepts.append(name)
        self.assertEqual(false_accepts, [])
        self.assertEqual(self.ledger["expected"], {
            "attacks": 19,
            "rejected": 19,
            "false_accepts": 0,
            "false_rejects": 0,
        })

    def test_failure_evidence_order_is_checksum_first_then_verdict_assertion(self):
        checksum = self.text.index("find . -type f ! -name checksums.sha256")
        verification = self.text.index("sha256sum -c checksums.sha256")
        assertion = self.text.index('test "$verdict" = "PASS"')
        self.assertLess(checksum, verification)
        self.assertLess(verification, assertion)
        self.assertIn("final-verdict.txt", self.text)
        self.assertIn("if: ${{ always() }}\n        uses: actions/upload-artifact@v4", self.text)

    def test_repository_backed_dispatcher_identity_precedes_candidate_work(self):
        authority = self.text.index("dispatcher-authority/by-revision")
        candidate_validation = self.text.index(
            '[[ "$CANDIDATE_REVISION" =~ ^[0-9a-f]{40}$ ]]'
        )
        candidate_fetch = self.text.index(
            'git fetch --no-tags --depth=1 origin "$CANDIDATE_REVISION"'
        )
        self.assertLess(authority, candidate_validation)
        self.assertLess(candidate_validation, candidate_fetch)
        self.assertIn("project_om_reviewed_dispatcher_authority", self.text)


if __name__ == "__main__":
    unittest.main()
