# Reproduce Cycle 122 PR #51 Safety recovery

Use the exact checkout authenticated in `authentication.json` and the dependency-complete interpreter recorded in `result.json`.

```bash
cd <exact-pr51-checkout>/research/operations/cycles/20260915T100347Z-cycle122-artifacts/source_mapping_v9_safety_recovery
env -i PATH=/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin:/usr/bin:/bin PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC /opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 safety_recovery.py
cmp fresh-receipt-1.json fresh-receipt-2.json
cmp candidate-receipt-1.json candidate-receipt-2.json
sha256sum fresh-receipt-1.json candidate-receipt-1.json authentication.json
```

The runner authenticates all 76 manifest identities and the 19,940-byte root before and after execution. Candidate acceptance runs happen only in temporary copies, so the pinned target remains read-only.
