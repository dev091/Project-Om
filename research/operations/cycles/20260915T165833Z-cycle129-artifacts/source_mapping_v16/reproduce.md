# Mapping v16 reproduction

Checkout source commit `921081973d39c380ccfdd92c2edb98348bd89d89` (tree `6cb7a9efed0f63046c3c2c54588d635ea498d204`) with exact PR57 ancestry and its retained cycle artifacts.

Run each command once with `PYTHONHASHSEED=0 TZ=UTC LC_ALL=C.UTF-8` and once with `PYTHONHASHSEED=733 TZ=Pacific/Kiritimati LC_ALL=C.UTF-8`:

    python3 -m unittest -q tests.test_count_provenance_v12 tests.test_count_provenance_v13 tests.test_count_provenance_v14 tests.test_count_provenance_v15 tests.test_count_provenance_v16
    python3 -m unittest -q tests.test_count_provenance_v16
    python3 -m unittest discover -s tests -q
    python3 -m compileall -q research tests

Replay the retained Cycle127 boundary and retained Safety339 harnesses from their exact cycle artifacts. Both must match every case with every failure counter at zero.

For the accounting result, call `derive_accounting` with `retained-components-receipt.json`, the exact repository-backed Cycle128 retained receipt, and the two `(repository-gate-receipt-N.json, repository-gate-run-N.txt)` pairs. The only accepted result is 126 gate cases, two repetitions, 3,438 component executions and 4,124 observed assertions, bound to PR57 head/tree.

The 143-test candidate repository gate validates v16 code. It does not retroactively alter the corrected 3,438/4,124 PR57 evidence aggregate.
