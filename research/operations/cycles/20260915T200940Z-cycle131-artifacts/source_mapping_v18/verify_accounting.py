from __future__ import annotations

import json
import pathlib

import count_provenance


HERE = pathlib.Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "20260915T155556Z-cycle128-artifacts/source_mapping_v15/retained-mapping-run-1.txt"


if __name__ == "__main__":
    pairs = [
        (
            (HERE / f"repository-gate-receipt-{run}.json").read_bytes(),
            (HERE / f"repository-gate-run-{run}.txt").read_bytes(),
        )
        for run in (1, 2)
    ]
    result = count_provenance.derive_accounting(
        (HERE / "retained-components-receipt.json").read_bytes(),
        SOURCE.read_bytes(),
        (HERE / "test-inventory.json").read_bytes(),
        pairs,
    )
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
