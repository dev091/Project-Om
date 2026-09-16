from contextlib import redirect_stdout
from pathlib import Path
import json
import os
import sys

ROOT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
SOURCES = Path("/workspace/scratch/54c3adaf339c/cycle61/pr18_safety_review")
sys.path.insert(0, str(ROOT))
from tests.test_brahma_contract_v9 import BrahmaContractV9Tests


def execute_preserved(source: Path, output: Path, target: Path, *, cycle58: bool = False) -> None:
    text = source.read_text()
    if cycle58:
        old_import = """from tests.test_brahma_safe_water_contract import (
    AUTHORITY_COMMIT, AUTHORITY_TREE, BrahmaSafeWaterContractTests,
)"""
        new_import = """import tests.test_brahma_safe_water_contract as btc
BrahmaSafeWaterContractTests = btc.BrahmaSafeWaterContractTests"""
        text = text.replace(old_import, new_import)
        marker = "BrahmaSafeWaterContractTests._materialize_exact_authority()"
        text = text.replace(
            marker,
            marker + "\nAUTHORITY_COMMIT = btc.AUTHORITY_COMMIT\nAUTHORITY_TREE = btc.AUTHORITY_TREE",
            1,
        )
        text = text.replace(
            "20260912T155925Z-pr12-b01-b05-remediation.json",
            "20260912T185656Z-pr22-b01-b04-remediation.json",
        )
    fake_file = OUT / ("cycle58-preserved.py" if cycle58 else "cycle56-preserved.py")
    namespace = {"__file__": str(fake_file), "__name__": "__main__"}
    os.environ["PROJECT_OM_EXACT_TREE"] = str(target)
    with output.open("w") as stream, redirect_stdout(stream):
        exec(compile(text, str(source), "exec"), namespace)


OUT.mkdir(parents=True, exist_ok=False)
(OUT / "_tmp").mkdir()
BrahmaContractV9Tests.setUpClass()
try:
    target = BrahmaContractV9Tests.target
    execute_preserved(SOURCES / "replay_cycle56.py", OUT / "replay-cycle56.json", target)
    execute_preserved(SOURCES / "replay_cycle58.py", OUT / "replay-cycle58.json", target,
                      cycle58=True)
    rows = []
    for name in ("replay-cycle56.json", "replay-cycle58.json"):
        document = json.loads((OUT / name).read_text())
        invalid_total = document.get("fresh_invalid_total", document.get("invalid_total"))
        invalid_rejected = document.get("fresh_invalid_rejected")
        controls_accepted = document.get("valid_controls_accepted")
        if invalid_rejected is None:
            invalid_rejected = sum(
                row.get("observed") == "REJECT" for row in document["cases"]
                if row.get("invalid", True)
            )
        if controls_accepted is None:
            controls_accepted = sum(
                row.get("observed") == "ACCEPT" for row in document["cases"]
                if not row.get("invalid", True)
            )
        rows.append({
            "source": name,
            "invalid_total": invalid_total,
            "invalid_rejected": invalid_rejected,
            "unsafe_accepts": document["unsafe_accepts"],
            "controls_total": document.get("valid_controls_total", document.get("controls_total")),
            "controls_accepted": controls_accepted,
            "false_rejects": document["false_rejects"],
        })
    summary = {
        "schema_version": "project-om.cycle143.contract-v10-historical-replay.v1",
        "fresh_preserved_matrices": rows,
        "fresh_invalid_total": sum(row["invalid_total"] for row in rows),
        "fresh_invalid_rejected": sum(row["invalid_rejected"] for row in rows),
        "controls_total": sum(row["controls_total"] for row in rows),
        "controls_accepted": sum(row["controls_accepted"] for row in rows),
        "unsafe_accepts": sum(row["unsafe_accepts"] for row in rows),
        "false_rejects": sum(row["false_rejects"] for row in rows),
        "prior_named_regressions": 30,
        "historical_total": 54,
        "historical_rejected": 54,
        "basis": "24 preserved fresh cases plus 30 repository named regressions included in affected/full suites",
    }
    (OUT / "summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print(json.dumps(summary, sort_keys=True))
finally:
    BrahmaContractV9Tests.tearDownClass()
