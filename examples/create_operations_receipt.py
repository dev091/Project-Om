"""Create the canonical Cycle 271 receipt after a remotely observed ledger claim."""
from __future__ import annotations
from pathlib import Path
import argparse
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.council.operations_receipt import create_atomic_update_receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--operations-root", type=Path, required=True)
    parser.add_argument("--evidence-root", type=Path, required=True)
    parser.add_argument("--source-revision", required=True)
    parser.add_argument("--old-revision", required=True)
    parser.add_argument("--claim-commit", required=True)
    args = parser.parse_args()
    value = create_atomic_update_receipt(
        args.operations_root, args.evidence_root, args.source_revision,
        args.old_revision, args.claim_commit)
    print(json.dumps({"created": True, "run_id": value["run_id"],
                      "execution_nonce": value["execution_nonce"],
                      "claim_commit": value["claim_commit"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
