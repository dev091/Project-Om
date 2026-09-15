# Reproduce Cycle 127 PR #56 Safety recovery

Use Python 3.12 on the exact PR #56 head. Authenticate every manifest entry by byte count, SHA-256 and Git blob SHA-1; recompute the path-byte-sorted canonical preimage and root.

In PYTHONHASHSEED=0, TZ=UTC, LC_ALL=C.UTF-8, and separately in PYTHONHASHSEED=733, TZ=Pacific/Kiritimati, LC_ALL=C.UTF-8:

1. Run python3 -m unittest tests.test_evidence_root_v14 -v.
2. Run the supplied retained 339-case Safety harness.
3. Run python3 -m unittest discover -s tests -v.
4. Run fresh_safety_recovery.py RECEIPT.

The fresh runner intentionally exits nonzero when any requested boundary is not satisfied. Compare normalized receipt bytes across environments. The observed rejection is expected: 28 Unicode format-control unsafe accepts and six invalid separator/relative-form calls into PurePosixPath before typed rejection per run.
