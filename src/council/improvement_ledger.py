"""Single-writer JSONL learning ledger; hash chaining is not authentication.

A separately retained head hash detects truncation. A writer with full file access
could rewrite the chain, so independent review and versioned backups are required.
"""
from __future__ import annotations
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator
import json
import os

from .self_improvement import canonical, digest, verify_report


EMPTY_LEDGER_HEAD = "0" * 64


@contextmanager
def _lock(path: Path) -> Iterator[None]:
    lock = path.with_name(path.name + ".lock")
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.close(fd)
        yield
    finally:
        lock.unlink()


def read_ledger(path: str | Path, expected_head: str | None = None) -> list[dict[str, Any]]:
    path = Path(path)
    rows, previous = [], "0" * 64
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                raise ValueError("blank or truncated ledger record")
            row = json.loads(line)
            recorded_hash = row.pop("entry_sha256", None)
            if row.get("sequence") != len(rows) + 1 or row.get("previous_sha256") != previous or digest(row) != recorded_hash:
                raise ValueError("ledger integrity failure")
            row["entry_sha256"] = recorded_hash
            rows.append(row)
            previous = recorded_hash
    if expected_head is not None and previous != expected_head:
        raise ValueError("ledger head mismatch/truncation")
    return rows


def used_validation_digests(path: str | Path, *, expected_head: str) -> tuple[str, ...]:
    """Read history only when its separately retained head is supplied and matches."""
    if not isinstance(expected_head, str) or len(expected_head) != 64:
        raise ValueError("an authenticated expected ledger head is mandatory")
    path = Path(path)
    if not path.exists() and expected_head != EMPTY_LEDGER_HEAD:
        raise ValueError("ledger missing for nonempty authenticated head")
    return tuple(row["payload"]["validation_digest"] for row in read_ledger(path, expected_head)
                 if row["kind"] == "evaluation" and row["payload"].get("validation_consumed"))


def record_cycle(path: str | Path, report: dict[str, Any], lessons: list[str], *,
                 expected_head: str) -> str:
    """Archive measured successes AND failures. Never marks production promoted."""
    if not verify_report(report):
        raise ValueError("invalid evaluation report digest")
    if not isinstance(lessons, list) or not lessons or any(not isinstance(x, str) or not x.strip() for x in lessons):
        raise ValueError("at least one nonempty lesson is required")
    if not isinstance(expected_head, str) or len(expected_head) != 64:
        raise ValueError("an authenticated expected ledger head is mandatory")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with _lock(path):
        if not path.exists() and expected_head != EMPTY_LEDGER_HEAD:
            raise ValueError("ledger missing for nonempty authenticated head")
        rows = read_ledger(path, expected_head)
        if any(r["payload"].get("report_sha256") == report["report_sha256"] for r in rows):
            raise ValueError("duplicate cycle report")
        if report.get("validation_consumed") and any(
            r["payload"].get("validation_consumed") and r["payload"].get("validation_digest") == report["validation_digest"]
            for r in rows
        ):
            raise ValueError("validation reuse detected; do not relabel repeat evaluation as fresh")
        row = {"sequence": len(rows) + 1, "previous_sha256": rows[-1]["entry_sha256"] if rows else "0" * 64,
               "recorded_at": datetime.now(timezone.utc).isoformat(), "kind": "evaluation",
               "payload": report, "lessons": lessons}
        row["entry_sha256"] = digest(row)
        with path.open("a", encoding="utf-8") as stream:
            stream.write(canonical(row) + "\n")
            stream.flush()
            os.fsync(stream.fileno())
        # Best-effort directory durability on POSIX. The returned head must still
        # be committed to an independent operations record before the next run.
        try:
            directory_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        except OSError:
            pass
        return row["entry_sha256"]
