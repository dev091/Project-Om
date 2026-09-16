#!/usr/bin/env python3
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

sys.path.insert(0, os.environ["PROJECT_ROOT"])
from src.brahma.evidence_adapter import load_evidence_package

SOURCE = Path(os.environ["MATRIX_TARGET"])
AUTHORITY = Path(os.environ["MATRIX_AUTHORITY"])


def run_case(relative: str) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="cycle142-metrology-missing-") as tmp:
        target = Path(tmp) / "target"
        shutil.copytree(SOURCE, target, symlinks=True)
        path = target / relative
        if path.is_dir():
            shutil.rmtree(path)
        else:
            path.unlink()
        try:
            load_evidence_package(target, authority_repository_root=AUTHORITY)
            return {"case": relative, "observed": "UNSAFE_ACCEPT", "error": None}
        except Exception as exc:
            return {"case": relative, "observed": "REJECT", "error": type(exc).__name__,
                    "message_class": "missing-path-os-error" if isinstance(exc, FileNotFoundError)
                    else str(exc),
                    "typed": type(exc) in {TypeError, ValueError}}


results = [run_case("src/brahma/safe_water.py"), run_case("src/brahma")]
print(json.dumps({
    "schema_version": "project-om.cycle142-brahma-contract-v9-missing-path-probe.v1",
    "results": results,
    "untyped_errors": sum(not row.get("typed", False) for row in results),
}, sort_keys=True, indent=2))
