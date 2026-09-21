"""Verify the Cycle 271 remote claim receipt and copy closed evidence."""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.council.operations_receipt import RECEIPT_PATH, verify_atomic_update_receipt
from src.council.self_improvement import canonical


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--operations-root", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--source-revision", required=True)
    args = parser.parse_args()
    value = verify_atomic_update_receipt(
        args.operations_root, args.evidence_root, args.source_revision)
    shutil.copy2(args.operations_root / RECEIPT_PATH,
                 args.evidence_root / "atomic-update-receipt.json")
    (args.evidence_root / "atomic-update-verification.json").write_text(
        canonical(value) + "\n")
    print(json.dumps(value, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
