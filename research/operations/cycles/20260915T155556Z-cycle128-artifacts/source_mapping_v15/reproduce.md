# Reproduce mapping v15

Use Python 3.12 and exact candidate head b09b844b6e1c83302e8b2850db5049a964988a7b.

In environment A (PYTHONHASHSEED=0, TZ=UTC, LC_ALL=C.UTF-8) and environment B (PYTHONHASHSEED=733, TZ=Pacific/Kiritimati, LC_ALL=C.UTF-8):

1. Run python3 -m unittest -q tests.test_evidence_root_v12 tests.test_evidence_root_v13 tests.test_evidence_root_v14 tests.test_evidence_root_v15. Expect 47/47.
2. Run retained-cycle127-safety.py RECEIPT. Expect 192/192 with all failure/callback counters zero.
3. Run retained-safety339.py RECEIPT. Expect 339/339 with all failure counters zero.
4. Run python3 -m unittest discover -s tests -q. Expect 126/126.
5. Run compileall over evidence_root.py, both harnesses, and tests/test_evidence_root_v15.py.

Run the Cycle123 retained mapping acceptance driver twice. Each invocation must derive 3,328 component executions and 4,014 observed assertions with all failure/drift counters zero. Compare paired JSON receipts byte-for-byte.

The payload manifest is written only after payload publication. Validate every entry against repository bytes, sort by exact UTF-8 path bytes, emit compact lexical-key JSON plus one LF per entry, concatenate, and SHA-256 the preimage.
