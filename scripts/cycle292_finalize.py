from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path


def atomic_write(path: Path, data: bytes) -> None:
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)


def ledger(evidence: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in sorted(p for p in evidence.rglob("*") if p.is_file()):
        relative = path.relative_to(evidence).as_posix()
        if relative == "checksums.json" or relative.endswith(".tmp"):
            continue
        result[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def finalize(evidence: Path, prior_status: str, dirty_text: str, required: tuple[str, ...]) -> int:
    evidence.mkdir(parents=True, exist_ok=True)
    missing = sorted(name for name in required if not (evidence / name).is_file())
    if type(prior_status) is not str or prior_status not in {"success", "failure", "cancelled"}:
        verdict = "FAIL_INVALID_PRIOR_STATUS"
    elif prior_status != "success":
        verdict = "FAIL_PREVIOUS_STEP"
    elif dirty_text:
        verdict = "FAIL_DIRTY"
    elif missing:
        verdict = "FAIL_MISSING_EVIDENCE"
    else:
        verdict = "PASS"
    atomic_write(evidence / "post-status.txt", dirty_text.encode())
    payload = {
        "schema_version": 1,
        "verdict": verdict,
        "prior_status": prior_status,
        "dirty": bool(dirty_text),
        "missing": missing,
    }
    atomic_write(evidence / "finalization.json", (json.dumps(payload, sort_keys=True) + "\n").encode())
    atomic_write(evidence / "checksums.json", (json.dumps(ledger(evidence), indent=2, sort_keys=True) + "\n").encode())
    return 0 if verdict == "PASS" else 1


def verify(evidence: Path) -> bool:
    try:
        checksums = json.loads((evidence / "checksums.json").read_text())
        final = json.loads((evidence / "finalization.json").read_text())
    except (OSError, json.JSONDecodeError):
        return False
    if type(checksums) is not dict or type(final) is not dict:
        return False
    for name, digest in checksums.items():
        if type(name) is not str or type(digest) is not str:
            return False
        path = evidence / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            return False
    return final.get("verdict") == "PASS"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--prior-status", required=True)
    parser.add_argument("--dirty-file", required=True)
    parser.add_argument("--required", action="append", default=[])
    args = parser.parse_args(argv)
    evidence = Path(args.evidence)
    try:
        dirty = Path(args.dirty_file).read_text(encoding="utf-8")
    except OSError:
        dirty = "DIRTY_STATUS_UNAVAILABLE\n"
    return finalize(evidence, args.prior_status, dirty, tuple(args.required))


if __name__ == "__main__":
    raise SystemExit(main())
