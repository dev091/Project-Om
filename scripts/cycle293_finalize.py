from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path


FINALIZATION = "finalization.json"
CHECKSUMS = "checksums.json"


def _fixed_root(runner_temp: Path, supplied: Path) -> Path:
    expected = (runner_temp / "cycle293-evidence").resolve(strict=False)
    actual = supplied.resolve(strict=False)
    if actual != expected:
        raise ValueError("EVIDENCE_ROOT_MISMATCH")
    return actual


def atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
        directory_fd = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


def ledger(evidence: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in sorted(item for item in evidence.rglob("*") if item.is_file()):
        relative = path.relative_to(evidence).as_posix()
        if relative == CHECKSUMS or relative.endswith(".tmp"):
            continue
        result[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def verify(evidence: Path) -> bool:
    try:
        checksums = json.loads((evidence / CHECKSUMS).read_text(encoding="utf-8"))
        final = json.loads((evidence / FINALIZATION).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if type(checksums) is not dict or type(final) is not dict:
        return False
    if set(final) != {"schema_version", "verdict", "prior_status", "dirty", "missing"}:
        return False
    if type(final["schema_version"]) is not int or final["schema_version"] != 1:
        return False
    if type(final["verdict"]) is not str or type(final["prior_status"]) is not str:
        return False
    if type(final["dirty"]) is not bool or type(final["missing"]) is not list:
        return False
    if any(type(item) is not str for item in final["missing"]):
        return False
    if FINALIZATION not in checksums or "post-status.txt" not in checksums:
        return False
    for name, digest in checksums.items():
        if type(name) is not str or type(digest) is not str or len(digest) != 64:
            return False
        relative = Path(name)
        if relative.is_absolute() or ".." in relative.parts:
            return False
        path = evidence / relative
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            return False
    return set(checksums) == set(ledger(evidence))


def finalize(
    evidence: Path,
    runner_temp: Path,
    prior_status: str,
    dirty_text: str,
    required: tuple[str, ...],
) -> int:
    root = _fixed_root(runner_temp, evidence)
    root.mkdir(parents=True, exist_ok=True)
    missing = sorted(name for name in required if not (root / name).is_file())
    valid_prior_status = type(prior_status) is str and prior_status in {"success", "failure", "cancelled"}
    recorded_prior_status = prior_status if type(prior_status) is str else f"<invalid:{type(prior_status).__name__}>"
    if not valid_prior_status:
        verdict = "FAIL_INVALID_PRIOR_STATUS"
    elif prior_status != "success":
        verdict = "FAIL_PREVIOUS_STEP"
    elif dirty_text:
        verdict = "FAIL_DIRTY"
    elif missing:
        verdict = "FAIL_MISSING_EVIDENCE"
    else:
        verdict = "PASS"
    atomic_write(root / "post-status.txt", dirty_text.encode())
    payload = {
        "schema_version": 1,
        "verdict": verdict,
        "prior_status": recorded_prior_status,
        "dirty": bool(dirty_text),
        "missing": missing,
    }
    atomic_write(root / FINALIZATION, (json.dumps(payload, sort_keys=True) + "\n").encode())
    atomic_write(root / CHECKSUMS, (json.dumps(ledger(root), indent=2, sort_keys=True) + "\n").encode())
    if not verify(root):
        return 2
    return 0 if verdict == "PASS" else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--evidence", required=True)
    parser.add_argument("--runner-temp", required=True)
    parser.add_argument("--prior-status", required=True)
    parser.add_argument("--dirty-file", required=True)
    parser.add_argument("--required", action="append", default=[])
    args = parser.parse_args(argv)
    try:
        dirty = Path(args.dirty_file).read_text(encoding="utf-8")
    except OSError:
        dirty = "DIRTY_STATUS_UNAVAILABLE\n"
    try:
        return finalize(
            Path(args.evidence), Path(args.runner_temp), args.prior_status, dirty, tuple(args.required)
        )
    except (OSError, ValueError) as exc:
        print(str(exc), file=os.sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
