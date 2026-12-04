#!/usr/bin/env python3
"""Replay the preserved Cycle 56/58 matrices against the Cycle 62 candidate.

The prior-30 cases are the two named repository tests run by the focused suite.
This wrapper executes the preserved twelve-case Cycle 56 and Cycle 58 source
bodies with only target-authority fixture compatibility substitutions.
"""

from __future__ import annotations

from contextlib import redirect_stdout
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
TARGET = HERE / "exact-work"
SOURCE = HERE.parent.parent / "cycle61"


def execute_preserved(source: Path, output: Path, *, cycle58: bool = False) -> None:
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
    fake_file = HERE / ("cycle58-preserved.py" if cycle58 else "cycle56-preserved.py")
    namespace = {"__file__": str(fake_file), "__name__": "__main__"}
    with output.open("w") as stream, redirect_stdout(stream):
        exec(compile(text, str(source), "exec"), namespace)


def main() -> None:
    os.environ["PROJECT_OM_EXACT_TREE"] = str(TARGET)
    (HERE / "_tmp").mkdir(exist_ok=True)
    execute_preserved(
        SOURCE / "pr18_safety_review/replay_cycle56.py",
        HERE / "replay-cycle56.json",
    )
    execute_preserved(
        SOURCE / "pr18_safety_review/replay_cycle58.py",
        HERE / "replay-cycle58.json",
        cycle58=True,
    )


if __name__ == "__main__":
    main()
