#!/usr/bin/env python3
"""Cycle 62 B02/B03 descriptor, mode, type and symlink regression matrix."""

from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import stat
import sys
import tempfile

OUT = Path(__file__).resolve().parent
ROOT = OUT / "work"
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from src.brahma.evidence_adapter import load_evidence_package, verify_evidence_receipt
from tests.test_brahma_safe_water_contract import (
    AUTHORITY_REL,
    TRUSTED_PATHS,
    BrahmaSafeWaterContractTests,
)

AUTHORITY_TMP = tempfile.TemporaryDirectory(prefix="project-om-c62-authority-")
AUTHORITY = Path(AUTHORITY_TMP.name)
BrahmaSafeWaterContractTests.authority_root = AUTHORITY
BrahmaSafeWaterContractTests._materialize_exact_authority()


def load(root: Path = ROOT, authority: Path = AUTHORITY):
    return load_evidence_package(root, authority_repository_root=authority)


def observe(case_id: str, invalid: bool, category: str, action):
    try:
        value = action()
        observed = "UNSAFE_ACCEPT" if invalid else "ACCEPT"
        error = None
        returned_type = type(value).__name__
    except Exception as exc:
        observed = "REJECT" if invalid else "FALSE_REJECT"
        error = {"type": type(exc).__name__, "message": str(exc)}
        returned_type = None
    return {
        "case_id": case_id,
        "category": category,
        "invalid": invalid,
        "observed": observed,
        "returned_type": returned_type,
        "error": error,
    }


def executable(root: Path, relative: str):
    path = root / relative
    mode = stat.S_IMODE(path.stat().st_mode)
    path.chmod(mode | 0o111)
    try:
        return load()
    finally:
        path.chmod(mode)


def external_symlink(root: Path, relative: str):
    path = root / relative
    backup = OUT / "tmp-external" / relative
    backup.parent.mkdir(parents=True, exist_ok=True)
    backup.write_bytes(path.read_bytes())
    path.unlink()
    path.symlink_to(backup)
    try:
        return load()
    finally:
        path.unlink()
        path.write_bytes(backup.read_bytes())


def fifo(root: Path, relative: str):
    path = root / relative
    backup = path.with_name(path.name + ".cycle62-backup")
    path.rename(backup)
    os.mkfifo(path)
    try:
        return load()
    finally:
        path.unlink()
        backup.rename(path)


def parent_symlink(root: Path, relative: str):
    directory = root / relative
    moved = directory.with_name("." + directory.name + "-cycle62-real")
    directory.rename(moved)
    directory.symlink_to(moved.name, target_is_directory=True)
    try:
        return load()
    finally:
        directory.unlink()
        moved.rename(directory)


def authority_executable():
    return executable(AUTHORITY, AUTHORITY_REL)


def authority_external_symlink():
    path = AUTHORITY / AUTHORITY_REL
    backup = path.with_name(path.name + ".cycle62-real")
    path.rename(backup)
    path.symlink_to(backup.name)
    try:
        return load()
    finally:
        path.unlink()
        backup.rename(path)


def authority_fifo():
    return fifo(AUTHORITY, AUTHORITY_REL)


def target_root_symlink():
    with tempfile.TemporaryDirectory(prefix="project-om-c62-target-root-") as tmp:
        linked = Path(tmp) / "target"
        linked.symlink_to(ROOT, target_is_directory=True)
        return load(root=linked)


def authority_root_symlink():
    with tempfile.TemporaryDirectory(prefix="project-om-c62-authority-root-") as tmp:
        linked = Path(tmp) / "authority"
        linked.symlink_to(AUTHORITY, target_is_directory=True)
        return load(authority=linked)


cases = []
for index, relative in enumerate(TRUSTED_PATHS, 1):
    cases.append(observe(
        f"C62-M{index:02d}-target-executable-{Path(relative).name}", True,
        "target-mode", lambda relative=relative: executable(ROOT, relative),
    ))
for index, relative in enumerate(TRUSTED_PATHS, 1):
    cases.append(observe(
        f"C62-S{index:02d}-target-final-symlink-{Path(relative).name}", True,
        "target-final-symlink", lambda relative=relative: external_symlink(ROOT, relative),
    ))
for index, relative in enumerate(TRUSTED_PATHS, 1):
    cases.append(observe(
        f"C62-N{index:02d}-target-fifo-{Path(relative).name}", True,
        "target-nonregular", lambda relative=relative: fifo(ROOT, relative),
    ))

for index, relative in enumerate(
    ("src/brahma", "research/evidence/packages"), 1
):
    cases.append(observe(
        f"C62-P{index:02d}-target-parent-symlink-{relative.replace('/', '-')}", True,
        "target-parent-symlink", lambda relative=relative: parent_symlink(ROOT, relative),
    ))
cases.append(observe(
    "C62-P03-authority-parent-symlink", True, "authority-parent-symlink",
    lambda: parent_symlink(AUTHORITY, "research/operations/authorities"),
))
cases.extend([
    observe("C62-A01-authority-executable", True, "authority-mode", authority_executable),
    observe("C62-A02-authority-final-symlink", True, "authority-final-symlink", authority_external_symlink),
    observe("C62-A03-authority-fifo", True, "authority-nonregular", authority_fifo),
    observe("C62-R01-target-root-symlink", True, "target-root-symlink", target_root_symlink),
    observe("C62-R02-authority-root-symlink", True, "authority-root-symlink", authority_root_symlink),
])

receipt = load()
cases.extend([
    observe("C62-C01-canonical-local-load", False, "control", load),
    observe("C62-C02-reverify-local-receipt", False, "control", lambda: verify_evidence_receipt(receipt)),
    observe("C62-C03-local-status", False, "control", lambda: receipt.authentication_state),
])

invalid = [case for case in cases if case["invalid"]]
controls = [case for case in cases if not case["invalid"]]
result = {
    "schema_version": "project-om.cycle62-b02-b03-targeted-matrix.v1",
    "target": {
        "revision": os.popen("git rev-parse HEAD").read().strip(),
        "tree": os.popen("git rev-parse HEAD^{tree}").read().strip(),
        "parent": os.popen("git rev-parse HEAD^").read().strip(),
    },
    "scope": "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH; PR24 remote B01 evaluated only by fresh connector aggregation",
    "cases": cases,
    "invalid_total": len(invalid),
    "invalid_rejected": sum(c["observed"] == "REJECT" for c in invalid),
    "unsafe_accepts": sum(c["observed"] == "UNSAFE_ACCEPT" for c in invalid),
    "controls_total": len(controls),
    "controls_accepted": sum(c["observed"] == "ACCEPT" for c in controls),
    "false_rejects": sum(c["observed"] == "FALSE_REJECT" for c in controls),
    "authentication_state": receipt.authentication_state,
}
result["decision"] = (
    "TARGETED_PASS" if result["unsafe_accepts"] == 0 and result["false_rejects"] == 0
    else "TARGETED_REJECT"
)
OUT.joinpath("targeted-matrix.json").write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)
print(json.dumps(result, indent=2, sort_keys=True))
AUTHORITY_TMP.cleanup()
