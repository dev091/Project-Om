# Preserved initial failures

No failing result was discarded or relabelled as a pass.

1. The first v16 unit invocation ran 17 tests and had two failing subtests. The test-only `derive` helper used truthiness to select a default gate-pair set, so explicit empty list and tuple adversarial inputs were replaced by positive controls. Diagnosis: test fixture defect, not production acceptance. The one permitted correction changed the helper to use the default only when `pairs is None`; the unchanged 17-test suite then passed in both environments.
2. The first reconstructed full-repository gate in both environments reached 141 tests and one import error because `research/RESEARCH-99-PROTOCOL.md` had not been copied into the analytical checkout. Diagnosis: incomplete checkout reconstruction, not repository code. After adding the exact PR57 dependency, the single retry passed 143/143 in both environments.

These failures are excluded from the corrected PR57 aggregate. They remain part of the candidate execution history.
