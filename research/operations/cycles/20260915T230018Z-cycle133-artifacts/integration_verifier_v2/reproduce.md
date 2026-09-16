# Cycle133 integration source-map verifier v2 reproduction

Exact rejected input: PR #61 head `1afbbb64b13bfd4c1859b31a9cb4c07478b2029b`, tree `2f94fe8b4108f5e7dcdf127402482eee818f886b`.

The two `pre-fix-safety-run-*.json` files reproduce the frozen Cycle132 red-team harness without changing it. Each run has five cases: four unsafe accepts (omission with adjusted caller count, duplicate with adjusted caller count, forged selected source/commit/tree/count, absolute external path with bool-as-int) and one untyped `TypeError` for a non-string path.

Run the v2 regression suite from a checkout of this candidate:

```text
python -m unittest -v research.operations.cycles.20260915T230018Z-cycle133-artifacts.integration_verifier_v2.test_verify_source_map_v2
```

Run the repository-backed verifier from a full checkout/fetch that contains the exact PR3, PR48 and PR60 commits named in `source-map-authority.json`:

```text
python research/operations/cycles/20260915T230018Z-cycle133-artifacts/integration_verifier_v2/verify_source_map_v2.py
```

The CLI deliberately has no caller-supplied authentication flag, source-map override or authority override. It authenticates the authority blob compiled into the reviewed verifier, authenticates the exact PR61 source-map bytes, validates the complete closed schema and all entry paths/types/provenance before repository operations, resolves every declared commit to the declared tree, reads each path from that commit, and compares the source bytes to the checked-out bytes.

The local build checkout used for this cycle was a content-only isolated Git initialization and did not contain the three exact source commit objects. Its two direct CLI attempts therefore fail closed as `REJECT GIT_COMMAND_FAILED`; those failures are retained in `a-direct-verifier.log` and `b-direct-verifier.log`. The exact positive repository path is exercised for all 233 entries by the v2 suite with a deterministic repository adapter; independent reviewers must replay the real Git path on the frozen published head.

