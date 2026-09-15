# Reproduce PR59 Safety disposition

Authenticate frozen PR59 head `c1fc80ef9f5a1882238cdf6245796ad5f81493a9`, tree `a012cb5deff6299c0f9db5bce3b1d931066f6ce5`, parent `16a0cc2c9761849bcdb0b09a1b123930ff98f20e`, and manifest blob `64c2c4411caf4b12128e583cd711a4ac0be759b6` before execution.

From each separate exact-target checkout, use the corresponding dependency-complete Python 3.12.14 interpreter and environment variables recorded in `replay-a.json` and `replay-b.json`. The exact commands, command SHA-256 values, exits, timings, test counts, and output identities are retained there.

Run the fresh matrix from the repository root:

    PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=17 TZ=UTC LC_ALL=C.UTF-8 ../cycle108_authority_path_v4_recovery/.venv/bin/python research/operations/cycles/20260915T185823Z-cycle130-artifacts/source_mapping_v17_safety/fresh_v17_safety.py . /tmp/cycle130-pr59-safety-a.json

    PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=991 TZ=Pacific/Chatham LC_ALL=C.UTF-8 ../cycle109_authority_path_v4_metrology/.venv-exact/bin/python research/operations/cycles/20260915T185823Z-cycle130-artifacts/source_mapping_v17_safety/fresh_v17_safety.py . /tmp/cycle130-pr59-safety-b.json

Expected current exit is 1 in both environments. Expected summary is `cases=470`, `matched=462`, `untyped_errors=5`, `unexpected_hash_rows=5`, `unexpected_callback_rows=1`, and every acceptance/false-rejection/drift/FD counter zero. The receipts must have SHA-256 `43a6ce697f4681e0c9d396a21e78b981e3ce56c6689ebdf9925ca7d29a74109f`.

Minimal failing call family: load the exact v17 `count_provenance.py`, component receipt, retained source receipt and two gate/log pairs as in `fresh_v17_safety.py`; replace only `source_receipt_raw` with `None`. The observed exception is `TypeError: object of type 'NoneType' has no len()` rather than `CountProvenanceError`. Replacing it with a same-length string reaches SHA-256 and yields `TypeError: Strings must be encoded before hashing`.
