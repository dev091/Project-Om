#!/usr/bin/env python3
"""Independent Cycle 63 filesystem and receipt attacks for frozen PR #23."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
from unittest.mock import patch

OUT = Path(__file__).resolve().parent
ROOT = OUT / "exact-work"
AUTHORITY = OUT / "exact-authority"
TMP = OUT / "_tmp" / "fresh-filesystem"
TMP.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import src.brahma.evidence_adapter as adapter
from src.brahma.evidence_adapter import load_evidence_package, verify_evidence_receipt
from tests.test_brahma_safe_water_contract import AUTHORITY_REL

TARGETS = (
    "research/evidence/packages/safe-water-cycle53.v1.json",
    "src/brahma/__init__.py",
    "src/brahma/evidence_adapter.py",
    "src/brahma/evidence_package_manifest.v2.json",
    "src/brahma/legacy_guards.py",
    "src/brahma/resources.py",
    "src/brahma/safe_water.py",
    "src/brahma/schemas.py",
)


def load(root: Path = ROOT, authority: Path = AUTHORITY):
    return load_evidence_package(root, authority_repository_root=authority)


def observe(case_id: str, invalid: bool, category: str, fn):
    try:
        value = fn()
        observed = "UNSAFE_ACCEPT" if invalid else "ACCEPT"
        error = None
        returned_type = type(value).__name__
    except Exception as exc:
        observed = "REJECT" if invalid else "FALSE_REJECT"
        error = {"type": type(exc).__name__, "message": str(exc)}
        returned_type = None
    return {
        "case_id": case_id,
        "invalid": invalid,
        "category": category,
        "observed": observed,
        "returned_type": returned_type,
        "error": error,
    }


def replace_with_directory(root: Path, relative: str):
    path = root / relative
    backup = path.with_name(path.name + ".c63-directory-backup")
    path.rename(backup)
    path.mkdir()
    try:
        return load()
    finally:
        path.rmdir()
        backup.rename(path)


def parent_symlink(root: Path, relative: str):
    path = root / relative
    directory = path.parent
    moved = directory.with_name("." + directory.name + "-c63-parent-real")
    directory.rename(moved)
    directory.symlink_to(moved.name, target_is_directory=True)
    try:
        return load()
    finally:
        directory.unlink()
        moved.rename(directory)


def authority_directory():
    path = AUTHORITY / AUTHORITY_REL
    backup = path.with_name(path.name + ".c63-directory-backup")
    path.rename(backup)
    path.mkdir()
    try:
        return load()
    finally:
        path.rmdir()
        backup.rename(path)


def authority_parent_symlink():
    path = AUTHORITY / AUTHORITY_REL
    directory = path.parent
    moved = directory.with_name("." + directory.name + "-c63-parent-real")
    directory.rename(moved)
    directory.symlink_to(moved.name, target_is_directory=True)
    try:
        return load()
    finally:
        directory.unlink()
        moved.rename(directory)


def missing_flag(name: str):
    value = getattr(os, name)
    delattr(os, name)
    try:
        return load()
    finally:
        setattr(os, name, value)


def swap_after_descriptor_read(root: Path, relative: str):
    path = root / relative
    backup = path.with_name(path.name + ".c63-open-inode")
    original_read = os.read
    swapped = False

    def intercept(descriptor: int, size: int):
        nonlocal swapped
        data = original_read(descriptor, size)
        try:
            opened = os.readlink(f"/proc/self/fd/{descriptor}")
        except OSError:
            opened = ""
        if not swapped and opened == str(path):
            path.rename(backup)
            shutil.copy2(backup, path)
            swapped = True
        return data

    try:
        with patch.object(adapter.os, "read", side_effect=intercept):
            return load()
    finally:
        if backup.exists():
            path.unlink(missing_ok=True)
            backup.rename(path)


def target_root_symlink():
    with tempfile.TemporaryDirectory(prefix="project-om-c63-root-", dir=TMP) as tmp:
        linked = Path(tmp) / "repository"
        linked.symlink_to(ROOT, target_is_directory=True)
        return load(root=linked)


def authority_root_symlink():
    with tempfile.TemporaryDirectory(prefix="project-om-c63-authority-root-", dir=TMP) as tmp:
        linked = Path(tmp) / "authority"
        linked.symlink_to(AUTHORITY, target_is_directory=True)
        return load(authority=linked)


def target_root_regular_file():
    with tempfile.TemporaryDirectory(prefix="project-om-c63-root-file-", dir=TMP) as tmp:
        path = Path(tmp) / "not-a-repository"
        path.write_text("not a directory\n")
        return load(root=path)


def authority_root_regular_file():
    with tempfile.TemporaryDirectory(prefix="project-om-c63-authority-file-", dir=TMP) as tmp:
        path = Path(tmp) / "not-an-authority"
        path.write_text("not a directory\n")
        return load(authority=path)


def promote_authentication_state():
    receipt = load()
    object.__setattr__(receipt, "authentication_state", "REMOTE_AUTHENTICATED")
    object.__setattr__(
        receipt,
        "receipt_sha256",
        adapter.sha256(adapter._canonical(adapter._receipt_payload(receipt))).hexdigest(),
    )
    return verify_evidence_receipt(receipt)


def promote_derived_state():
    receipt = load()
    object.__setattr__(receipt, "derived_evidence_state", "PASS")
    object.__setattr__(
        receipt,
        "receipt_sha256",
        adapter.sha256(adapter._canonical(adapter._receipt_payload(receipt))).hexdigest(),
    )
    return verify_evidence_receipt(receipt)


def tamper_target_and_reseal():
    receipt = load()
    object.__setattr__(receipt, "authorized_target_revision", "1" * 40)
    object.__setattr__(
        receipt,
        "receipt_sha256",
        adapter.sha256(adapter._canonical(adapter._receipt_payload(receipt))).hexdigest(),
    )
    return verify_evidence_receipt(receipt)


cases = []
for i, relative in enumerate(TARGETS, 1):
    cases.append(observe(
        f"C63-D{i:02d}-target-directory-{Path(relative).name}", True,
        "target-directory", lambda relative=relative: replace_with_directory(ROOT, relative),
    ))
for i, relative in enumerate(TARGETS, 1):
    cases.append(observe(
        f"C63-P{i:02d}-target-immediate-parent-symlink-{Path(relative).name}", True,
        "target-parent-symlink", lambda relative=relative: parent_symlink(ROOT, relative),
    ))
for i, relative in enumerate(TARGETS, 1):
    cases.append(observe(
        f"C63-T{i:02d}-target-reopened-inode-{Path(relative).name}", True,
        "target-toctou", lambda relative=relative: swap_after_descriptor_read(ROOT, relative),
    ))

cases.extend([
    observe("C63-A01-authority-directory", True, "authority-directory", authority_directory),
    observe("C63-A02-authority-parent-symlink", True, "authority-parent-symlink", authority_parent_symlink),
    observe("C63-A03-authority-reopened-inode", True, "authority-toctou", lambda: swap_after_descriptor_read(AUTHORITY, AUTHORITY_REL)),
])
for name in ("O_CLOEXEC", "O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"):
    cases.append(observe(
        f"C63-F-{name}-missing", True, "missing-host-flag",
        lambda name=name: missing_flag(name),
    ))
cases.extend([
    observe("C63-R01-target-root-symlink", True, "root-ambiguity", target_root_symlink),
    observe("C63-R02-authority-root-symlink", True, "root-ambiguity", authority_root_symlink),
    observe("C63-R03-target-root-regular-file", True, "root-ambiguity", target_root_regular_file),
    observe("C63-R04-authority-root-regular-file", True, "root-ambiguity", authority_root_regular_file),
    observe("C63-S01-promote-authentication-and-reseal", True, "status-promotion", promote_authentication_state),
    observe("C63-S02-promote-evidence-state-and-reseal", True, "status-promotion", promote_derived_state),
    observe("C63-S03-tamper-target-and-reseal", True, "receipt-tamper", tamper_target_and_reseal),
])

receipt = load()
cases.extend([
    observe("C63-C01-canonical-load", False, "control", load),
    observe("C63-C02-reverify-receipt", False, "control", lambda: verify_evidence_receipt(receipt)),
    observe("C63-C03-local-state", False, "control", lambda: receipt.authentication_state),
])

invalid = [case for case in cases if case["invalid"]]
controls = [case for case in cases if not case["invalid"]]
result = {
    "schema_version": "project-om.cycle63-pr23-fresh-filesystem-attacks.v1",
    "target": {
        "pull_request": 23,
        "revision": os.popen("git rev-parse HEAD").read().strip(),
        "tree": os.popen("git rev-parse HEAD^{tree}").read().strip(),
        "parent": os.popen("git rev-parse HEAD^").read().strip(),
    },
    "cases": cases,
    "invalid_total": len(invalid),
    "invalid_rejected": sum(case["observed"] == "REJECT" for case in invalid),
    "unsafe_accepts": sum(case["observed"] == "UNSAFE_ACCEPT" for case in invalid),
    "controls_total": len(controls),
    "controls_accepted": sum(case["observed"] == "ACCEPT" for case in controls),
    "false_rejects": sum(case["observed"] == "FALSE_REJECT" for case in controls),
    "loader_state": receipt.authentication_state,
}
result["decision"] = (
    "PASS_B02_B03" if result["unsafe_accepts"] == 0 and result["false_rejects"] == 0
    else "REJECT_B02_B03"
)
(OUT / "fresh-filesystem-results.json").write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n"
)
print(json.dumps(result, indent=2, sort_keys=True))
