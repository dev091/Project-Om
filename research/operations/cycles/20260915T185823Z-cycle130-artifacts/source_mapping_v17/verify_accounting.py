from __future__ import annotations

import importlib.util
import json
import pathlib


ROOT = pathlib.Path(__file__).resolve().parents[5]
HERE = pathlib.Path(__file__).resolve().parent
SOURCE = ROOT / (
    "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
    "source_mapping_v15/retained-mapping-run-1.txt"
)
V16 = ROOT / (
    "research/operations/cycles/20260915T165833Z-cycle129-artifacts/"
    "source_mapping_v16"
)
SPEC = importlib.util.spec_from_file_location("cycle130_count_provenance", HERE / "count_provenance.py")
assert SPEC is not None and SPEC.loader is not None
counting = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(counting)


result = counting.derive_accounting(
    (HERE / "retained-components-receipt.json").read_bytes(),
    SOURCE.read_bytes(),
    [
        (
            (HERE / f"repository-gate-receipt-{run}.json").read_bytes(),
            (V16 / f"repository-gate-run-{run}.txt").read_bytes(),
        )
        for run in (1, 2)
    ],
)
print(json.dumps(result, sort_keys=True, separators=(",", ":")))
