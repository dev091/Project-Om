# Reproduce Cycle 123 PR #52 Safety review

Use an exact checkout of draft PR #52 head `99f10a1ec247d529675f9b839b5c60b1979736db` on supported Python 3.12. Authenticate tree `f3ba15c5d8a253d89d510e59171cc4fa4088c89c`, manifest blob `22e30d3a5d5ca9f7531a1177db7d573ddb041126`, all 64 manifest identities, the 16,894-byte canonical preimage and root `8211ba694bf2bfb90206e9cdadcb4887dba76a17adcdc2180e80d6eacb7bf605` before execution.

Run:

```bash
PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC timeout 900 python3 research/operations/cycles/20260915T103425Z-cycle123-artifacts/source_mapping_v10/run_acceptance.py
PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC python3 fresh_safety.py fresh-run-1.json
PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC python3 fresh_safety.py fresh-run-2.json
sha256sum fresh-run-1.json fresh-run-2.json
cmp -s fresh-run-1.json fresh-run-2.json
```

Re-authenticate the exact head/tree/manifest/root after execution. Expected independent result is 115 cases per run, 103 matched, 12 unsafe accepts, zero false rejects, zero untyped errors, zero wrong-type hash calls, zero FD delta and byte-identical receipts with SHA-256 `b4330988049f0c0e58f44822d29cf922374af1565fddcf6190c571d71db5ed68`.
