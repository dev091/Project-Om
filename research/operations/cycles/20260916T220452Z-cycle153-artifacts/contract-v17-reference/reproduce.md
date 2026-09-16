# Reproduce the Cycle 153 lead reference proof

This procedure reproduces a narrow lead-assistant reference proof. It does not reproduce an independent review or certify PR #78.

1. Check out commit `130ab6043774af2dc78c7a7412e5d7c363a358ee` in an isolated worktree and verify `src/council/artifact_manifest.py` is Git blob `59b92cac0581b6f8dfbfba2bcb861881dd7077cd`.
2. From the checkout root, apply `reference.patch` without changing any other file.
3. Verify the patched source is 20,959 bytes with SHA-256 `6c24b5763011b3caa993cce939c0d3e3c49c05237f17b9163bfc8db75ae745db`.
4. Place the patched source beside `probe.py` under the filename `cycle152_probe_artifact_manifest.py`.
5. Run `python -m py_compile cycle152_probe_artifact_manifest.py probe.py` twice; each exit code must be `0`.
6. Run `python probe.py` twice. Each JSON result must report `passed=true`, `case_count=11`, `callbacks_delta=0` for every callback-bearing rejection, and the same two valid-control roots recorded in `result.json`.

Any source-identity mismatch, patch conflict, callback execution, unexpected acceptance, root drift, untyped error, or differing repeat result falsifies this reference proof.
