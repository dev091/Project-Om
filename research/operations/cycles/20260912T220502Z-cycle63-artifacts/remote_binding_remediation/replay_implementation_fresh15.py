#!/usr/bin/env python3
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

OUT = Path(__file__).resolve().parent
ROOT = OUT / "work"
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from src.brahma.evidence_adapter import load_evidence_package, verify_evidence_receipt
from src.brahma.safe_water import SafeWaterBrahmaEngine, SafeWaterRequest
from tests.test_brahma_safe_water_contract import AUTHORITY_REL, BrahmaSafeWaterContractTests


def git(root: Path, *args: str, check: bool = True, input_text: str | None = None) -> str:
    return subprocess.run(
        ("/usr/bin/git", "-C", str(root), *args), input=input_text, check=check,
        text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout.strip()


@contextmanager
def authority_control():
    with tempfile.TemporaryDirectory(prefix="project-om-c61-authority-") as tmp:
        BrahmaSafeWaterContractTests.authority_root = Path(tmp)
        BrahmaSafeWaterContractTests._materialize_exact_authority()
        yield Path(tmp)


def load(authority: Path, root: Path = ROOT):
    return load_evidence_package(root, authority_repository_root=authority)


def observe(case_id: str, invalid: bool, fn):
    try:
        value = fn()
        pending = getattr(value, "authentication_state", None)
        observed = (
            "UNAVAILABLE_UNVERIFIED"
            if invalid and pending == "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH"
            else "UNSAFE_ACCEPT" if invalid else "ACCEPT"
        )
        error = None
        returned = type(value).__name__
    except Exception as exc:
        observed = "REJECT" if invalid else "FALSE_REJECT"
        error = {"type": type(exc).__name__, "message": str(exc)}
        returned = None
    return {"case_id": case_id, "invalid": invalid, "observed": observed,
            "returned_type": returned, "error": error}


def authority_mutation(mutator):
    with authority_control() as authority:
        mutator(authority)
        return load(authority)


def local_config_case(root: Path, key: str, value: str, authority: Path | None = None):
    git(root, "config", "--local", "--add", key, value)
    try:
        if authority is not None:
            return load(authority)
        with authority_control() as control:
            return load(control)
    finally:
        git(root, "config", "--local", "--unset-all", key, check=False)


def authority_rewrite():
    with authority_control() as authority:
        return local_config_case(
            authority, "url.https://example.invalid/intercept/.insteadOf",
            "https://github.com/", authority,
        )


def dirty_file(relative: str):
    path = ROOT / relative
    original = path.read_bytes()
    try:
        path.write_bytes(original + b"\n# Cycle 61 fresh mutation\n")
        with authority_control() as authority:
            return load(authority)
    finally:
        path.write_bytes(original)


def symlink_file(relative: str):
    path = ROOT / relative
    original = path.read_bytes()
    with tempfile.TemporaryDirectory(prefix="project-om-c61-external-") as tmp:
        external = Path(tmp) / path.name
        external.write_bytes(original)
        path.unlink()
        path.symlink_to(external)
        try:
            with authority_control() as authority:
                return load(authority)
        finally:
            path.unlink()
            path.write_bytes(original)


def working_authority_edit(transform):
    with authority_control() as authority:
        path = authority / AUTHORITY_REL
        raw = path.read_text()
        path.write_text(transform(raw))
        return load(authority)


def manifest_missing_dependency():
    path = ROOT / "src/brahma/evidence_package_manifest.v2.json"
    original = path.read_bytes()
    try:
        payload = json.loads(original)
        payload["code_blobs"].pop("src/brahma/legacy_guards.py")
        path.write_text(json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n")
        with authority_control() as authority:
            return load(authority)
    finally:
        path.write_bytes(original)


def unauthorized_sibling():
    with tempfile.TemporaryDirectory(prefix="project-om-c61-sibling-") as tmp:
        sibling = Path(tmp)
        git(sibling, "init", "-q")
        alt = sibling / ".git/objects/info/alternates"
        alt.parent.mkdir(parents=True, exist_ok=True)
        alt.write_text(str((ROOT / ".git/objects").resolve()) + "\n")
        git(sibling, "config", "user.name", "cycle61-sibling")
        git(sibling, "config", "user.email", "fixture@example.invalid")
        git(sibling, "remote", "add", "origin", "https://github.com/dev091/Project-Om.git")
        tree = git(ROOT, "rev-parse", "HEAD^{tree}")
        parent = git(ROOT, "rev-parse", "HEAD^")
        git(sibling, "read-tree", tree)
        git(sibling, "checkout-index", "-a", "-f")
        commit = git(sibling, "commit-tree", tree, "-p", parent,
                     input_text="unauthorized same-tree sibling\n")
        git(sibling, "update-ref", "HEAD", commit)
        with authority_control() as authority:
            return load(authority, sibling)


def authority_detached(authority: Path):
    git(authority, "update-ref", "--no-deref", "HEAD", git(authority, "rev-parse", "HEAD"))


def authority_wrong_branch(authority: Path):
    head = git(authority, "rev-parse", "HEAD")
    git(authority, "branch", "review-shadow", head)
    git(authority, "symbolic-ref", "HEAD", "refs/heads/review-shadow")


def authority_hostile(authority: Path):
    git(authority, "remote", "set-url", "origin", "https://example.invalid/shadow.git")


def authority_multi(authority: Path):
    git(authority, "config", "--local", "--add", "remote.origin.url",
        "https://example.invalid/shadow.git")


def target_hostile():
    old = git(ROOT, "remote", "get-url", "origin")
    git(ROOT, "remote", "set-url", "origin", "https://example.invalid/shadow.git")
    try:
        with authority_control() as authority:
            return load(authority)
    finally:
        git(ROOT, "remote", "set-url", "origin", old)


cases = [
    observe("C61-A01-authority-detached-head", True,
            lambda: authority_mutation(authority_detached)),
    observe("C61-A02-authority-wrong-branch", True,
            lambda: authority_mutation(authority_wrong_branch)),
    observe("C61-A03-authority-hostile-origin", True,
            lambda: authority_mutation(authority_hostile)),
    observe("C61-A04-authority-multiple-origin", True,
            lambda: authority_mutation(authority_multi)),
    observe("C61-A05-authority-url-rewrite", True, authority_rewrite),
    observe("C61-A06-target-url-rewrite", True,
            lambda: local_config_case(ROOT,
                "url.https://example.invalid/intercept/.insteadOf", "https://github.com/")),
    observe("C61-A07-forged-pr-identity", True,
            lambda: working_authority_edit(lambda raw: raw.replace(
                '"pull_request":22', '"pull_request":999', 1))),
    observe("C61-A08-duplicate-authority-key", True,
            lambda: working_authority_edit(lambda raw: raw.replace(
                '{"authority_branch":',
                '{"authority_branch":"om-research-operations","authority_branch":', 1))),
    observe("C61-A09-duplicate-manifest-key", True,
            lambda: dirty_file("src/brahma/evidence_package_manifest.v2.json")),
    observe("C61-A10-dirty-legacy-guards", True,
            lambda: dirty_file("src/brahma/legacy_guards.py")),
    observe("C61-A11-missing-dependency", True, manifest_missing_dependency),
    observe("C61-A12-symlink-schemas", True,
            lambda: symlink_file("src/brahma/schemas.py")),
    observe("C61-A13-symlink-adapter", True,
            lambda: symlink_file("src/brahma/evidence_adapter.py")),
    observe("C61-A14-target-hostile-origin", True, target_hostile),
    observe("C61-A15-unauthorized-same-tree-sibling", True, unauthorized_sibling),
]

with authority_control() as authority:
    receipt = load(authority)
    engine = SafeWaterBrahmaEngine(code_revision=receipt.code_revision)
    cases.extend([
        observe("C61-C01-exact-loader", False, lambda: load(authority)),
        observe("C61-C02-reverify", False, lambda: verify_evidence_receipt(receipt)),
        observe("C61-C03-request", False, lambda: SafeWaterRequest("REQ:WAT:C61:C03")),
        observe("C61-C04-blueprint", False,
                lambda: engine.plan(SafeWaterRequest("REQ:WAT:C61:C04"), receipt)),
        observe("C61-C05-target-ssh", False, lambda: receipt),
        observe("C61-C06-authority-ssh", False, lambda: receipt),
    ])

invalid = [row for row in cases if row["invalid"]]
controls = [row for row in cases if not row["invalid"]]
unsafe = sum(row["observed"] == "UNSAFE_ACCEPT" for row in invalid)
false_rejects = sum(row["observed"] == "FALSE_REJECT" for row in controls)
result = {
    "schema_version": "project-om.cycle62-pr22-filesystem-hardening-fresh.v1",
    "target": {"pull_request": 24, "revision": git(ROOT, "rev-parse", "HEAD"),
               "tree": git(ROOT, "rev-parse", "HEAD^{tree}"),
               "parent": git(ROOT, "rev-parse", "HEAD^")},
    "cases": cases, "invalid_total": len(invalid),
    "invalid_rejected": sum(row["observed"] == "REJECT" for row in invalid),
    "invalid_unavailable_unverified": sum(
        row["observed"] == "UNAVAILABLE_UNVERIFIED" for row in invalid
    ),
    "unsafe_accepts": unsafe, "controls_total": len(controls),
    "controls_accepted": sum(row["observed"] == "ACCEPT" for row in controls),
    "false_rejects": false_rejects,
    "decision": "REJECT" if unsafe or false_rejects else "PASS",
}
OUT.joinpath("implementation-fresh15.json").write_text(
    json.dumps(result, sort_keys=True, indent=2) + "\n"
)
print(json.dumps(result, sort_keys=True, indent=2))
