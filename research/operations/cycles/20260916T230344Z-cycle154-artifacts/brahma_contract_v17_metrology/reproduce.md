# Reproduction

Runtime: `/root/cycle154_v17_metrology`. Target source blob: `e49c0c09d68ac16cbb1fa21b4799a3bbc013b554`.

From either isolated source snapshot with the exact PR #79 source/test/doc blobs:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python ../cycle154-contract-v17-evidence/brahma_contract_v17_metrology/fresh_perturbations.py result.json
```

Expected rejected result per run: `cases=38`, `unsafe_accepts=2`, `premature_callbacks=2`, `untyped_errors=0`, `control_drift=0`; process exit 1. The two failing rows are the schema-key `str`-subclass attacks against `root_preimage()` and `root_sha256()`, each with 19 callbacks.

See `run-a/perturbations.json` and `run-b/perturbations.json` for complete typed outcomes and control roots.
