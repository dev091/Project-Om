# Reproduce Cycle 123 PR #52 Metrology review

Target draft PR #52 exact head `99f10a1ec247d529675f9b839b5c60b1979736db`, tree `f3ba15c5d8a253d89d510e59171cc4fa4088c89c`.

From each of two separately materialized, manifest-authenticated exact checkouts:

```bash
PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC python3 research/operations/cycles/20260915T103425Z-cycle123-artifacts/source_mapping_v10/run_acceptance.py
```

Then run `fresh_metrology.py` against the exact `acceptance_accounting.py` twice, once with `PYTHONHASHSEED=1, TZ=UTC` and once with `PYTHONHASHSEED=8675309, TZ=Etc/UTC`. Compare the two fresh JSON receipts byte-for-byte. The harness checks valid/wrong totals, exact dict/key/value types, equality bombs, 4,096-/65,536-/1,000,000-bit integer rejection, inclusive/exclusive integer bounds, disposable-copy isolation, 2,000 valid calls for descriptor changes, runtime bounds, and host-path leakage.
