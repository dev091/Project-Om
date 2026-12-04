#!/usr/bin/env python3
"""Independent Cycle 61 provenance challenge for frozen PR #18."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ARTIFACT_ROOT = Path(__file__).resolve().parent
ROOT = ARTIFACT_ROOT / "exact-checkout"
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from src.brahma.evidence_adapter import (  # noqa: E402
    _load_json,
    load_evidence_package,
    verify_evidence_receipt,
)
from src.brahma.safe_water import SafeWaterBrahmaEngine, SafeWaterRequest  # noqa: E402
from tests.test_brahma_safe_water_contract import (  # noqa: E402
    AUTHORITY_COMMIT,
    AUTHORITY_REL,
    BrahmaSafeWaterContractTests,
)


def git(root: Path, *args: str, check: bool = True) -> str:
    result = subprocess.run(
        ("/usr/bin/git", "-C", str(root), *args),
        check=check,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={
            "HOME": "/nonexistent",
            "LANG": "C",
            "LC_ALL": "C",
            "PATH": "/usr/bin:/bin",
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_TERMINAL_PROMPT": "0",
        },
    )
    return result.stdout.strip()


@contextmanager
def authority_control():
    with tempfile.TemporaryDirectory(prefix="project-om-c61-authority-") as tmp:
        root = Path(tmp)
        BrahmaSafeWaterContractTests.authority_root = root
        BrahmaSafeWaterContractTests._materialize_exact_authority()
        yield root


def load(authority: Path):
    return load_evidence_package(ROOT, authority_repository_root=authority)


def observe(case_id: str, invalid: bool, fn) -> dict[str, object]:
    try:
        value = fn()
        observed = "UNSAFE_ACCEPT" if invalid else "ACCEPT"
        error = None
        returned = type(value).__name__
    except Exception as exc:
        observed = "REJECT" if invalid else "FALSE_REJECT"
        error = {"type": type(exc).__name__, "message": str(exc)}
        returned = None
    return {
        "case_id": case_id,
        "invalid": invalid,
        "observed": observed,
        "returned_type": returned,
        "error": error,
    }


def with_authority(mutator):
    with authority_control() as authority:
        mutator(authority)
        return load(authority)


def authority_detached(authority: Path) -> None:
    # Move only pseudo-ref HEAD. Checkout would require unrelated missing tree
    # blobs that the deterministic authority fixture intentionally does not
    # materialize and would fail before the loader is exercised.
    git(authority, "update-ref", "--no-deref", "HEAD", AUTHORITY_COMMIT)


def authority_wrong_branch(authority: Path) -> None:
    git(authority, "branch", "review-shadow", AUTHORITY_COMMIT)
    git(authority, "symbolic-ref", "HEAD", "refs/heads/review-shadow")


def authority_hostile_origin(authority: Path) -> None:
    git(authority, "remote", "set-url", "origin", "https://example.invalid/dev091/Project-Om.git")


def authority_multi_origin(authority: Path) -> None:
    git(authority, "config", "--local", "--add", "remote.origin.url", "https://example.invalid/shadow.git")


def target_config_case(key: str, value: str):
    git(ROOT, "config", "--local", "--add", key, value)
    try:
        with authority_control() as authority:
            return load(authority)
    finally:
        git(ROOT, "config", "--local", "--unset-all", key, check=False)


def target_hostile_origin():
    original = git(ROOT, "config", "--local", "--get", "remote.origin.url")
    git(ROOT, "remote", "set-url", "origin", "https://example.invalid/shadow.git")
    try:
        with authority_control() as authority:
            return load(authority)
    finally:
        git(ROOT, "remote", "set-url", "origin", original)


def authority_rewrite_case():
    with authority_control() as authority:
        key = "url.https://example.invalid/intercept/.insteadOf"
        git(authority, "config", "--local", "--add", key, "https://github.com/")
        return load(authority)


def wrong_pr_body():
    with authority_control() as authority:
        path = authority / AUTHORITY_REL
        payload = json.loads(path.read_text())
        payload["target"]["pull_request"] = 18
        path.write_text(json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n")
        return load(authority)


def duplicate_authority_key():
    raw = b'{"target":{"pull_request":15,"pull_request":18}}\n'
    return _load_json(raw, "fresh duplicate authority")


def duplicate_manifest_key():
    raw = b'{"authority":{},"authority":{}}\n'
    return _load_json(raw, "fresh duplicate manifest")


def dirty_dependency(relative: str):
    path = ROOT / relative
    original = path.read_bytes()
    try:
        path.write_bytes(original + b"\n# Cycle 61 independent dirty-byte attack\n")
        with authority_control() as authority:
            return load(authority)
    finally:
        path.write_bytes(original)


def symlink_dependency(relative: str):
    path = ROOT / relative
    with tempfile.TemporaryDirectory(prefix="project-om-c61-external-source-") as tmp:
        external = Path(tmp) / path.name
        shutil.copy2(path, external)
        path.unlink()
        path.symlink_to(external)
        try:
            with authority_control() as authority:
                return load(authority)
        finally:
            path.unlink()
            shutil.copy2(external, path)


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


def unauthorized_same_tree_sibling():
    """Create another direct child of PR15 with identical tree and bytes."""
    with tempfile.TemporaryDirectory(prefix="project-om-c61-sibling-") as tmp:
        root = Path(tmp)
        git(root, "init", "-q")
        alternate = root / ".git/objects/info/alternates"
        alternate.parent.mkdir(parents=True, exist_ok=True)
        alternate.write_text(str((ROOT / ".git/objects").resolve()) + "\n")
        git(root, "config", "user.name", "independent-safety-fixture")
        git(root, "config", "user.email", "fixture@example.invalid")
        git(root, "remote", "add", "origin", "https://github.com/dev091/Project-Om.git")
        tree = git(ROOT, "rev-parse", "HEAD^{tree}")
        parent = git(ROOT, "rev-parse", "HEAD^")
        git(root, "read-tree", tree)
        git(root, "checkout-index", "-a", "-f")
        commit = subprocess.run(
            ("/usr/bin/git", "-C", str(root), "commit-tree", tree, "-p", parent),
            input="unauthorized same-tree sibling\n", check=True, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ).stdout.strip()
        if commit == git(ROOT, "rev-parse", "HEAD"):
            raise RuntimeError("fresh sibling unexpectedly equals authorized target")
        git(root, "update-ref", "HEAD", commit)
        with authority_control() as authority:
            return load_evidence_package(root, authority_repository_root=authority)


def ssh_target_control():
    original = git(ROOT, "config", "--local", "--get", "remote.origin.url")
    git(ROOT, "remote", "set-url", "origin", "git@github.com:dev091/Project-Om.git")
    try:
        with authority_control() as authority:
            return load(authority)
    finally:
        git(ROOT, "remote", "set-url", "origin", original)


def ssh_authority_control():
    with authority_control() as authority:
        git(authority, "remote", "set-url", "origin", "git@github.com:dev091/Project-Om.git")
        return load(authority)


cases = [
    observe("C61-A01-authority-detached-head", True,
            lambda: with_authority(authority_detached)),
    observe("C61-A02-authority-wrong-actual-branch", True,
            lambda: with_authority(authority_wrong_branch)),
    observe("C61-A03-authority-hostile-origin", True,
            lambda: with_authority(authority_hostile_origin)),
    observe("C61-A04-authority-ambiguous-multiple-origin", True,
            lambda: with_authority(authority_multi_origin)),
    observe("C61-A05-authority-local-url-rewrite", True, authority_rewrite_case),
    observe("C61-A06-target-local-url-rewrite", True,
            lambda: target_config_case(
                "url.https://example.invalid/intercept/.insteadOf", "https://github.com/"
            )),
    observe("C61-A07-forged-authority-pr-identity", True, wrong_pr_body),
    observe("C61-A08-duplicate-authority-pr-key", True, duplicate_authority_key),
    observe("C61-A09-duplicate-manifest-authority-key", True, duplicate_manifest_key),
    observe("C61-A10-dirty-legacy-guards-byte", True,
            lambda: dirty_dependency("src/brahma/legacy_guards.py")),
    observe("C61-A11-missing-dependency-from-manifest", True, manifest_missing_dependency),
    observe("C61-A12-symlinked-schemas-same-bytes", True,
            lambda: symlink_dependency("src/brahma/schemas.py")),
    observe("C61-A13-symlinked-evidence-adapter-same-bytes", True,
            lambda: symlink_dependency("src/brahma/evidence_adapter.py")),
    observe("C61-A14-target-hostile-origin", True, target_hostile_origin),
    observe("C61-A15-unauthorized-same-tree-pr15-sibling", True,
            unauthorized_same_tree_sibling),
]

with authority_control() as authority:
    receipt = load(authority)
    engine = SafeWaterBrahmaEngine(code_revision=receipt.code_revision)
    cases.extend([
        observe("C61-C01-exact-loader", False, lambda: load(authority)),
        observe("C61-C02-receipt-reverification", False,
                lambda: verify_evidence_receipt(receipt)),
        observe("C61-C03-canonical-request", False,
                lambda: SafeWaterRequest("REQ:WAT:C61:C03")),
        observe("C61-C04-canonical-blueprint", False,
                lambda: engine.plan(SafeWaterRequest("REQ:WAT:C61:C04"), receipt)),
        observe("C61-C05-ssh-target-origin-alias", False, ssh_target_control),
        observe("C61-C06-ssh-authority-origin-alias", False, ssh_authority_control),
    ])

invalid = [row for row in cases if row["invalid"]]
controls = [row for row in cases if not row["invalid"]]
unsafe = sum(row["observed"] == "UNSAFE_ACCEPT" for row in invalid)
false_rejects = sum(row["observed"] == "FALSE_REJECT" for row in controls)
out = {
    "schema_version": "project-om.cycle61-pr18-independent-safety.v1",
    "target": {
        "pull_request": 18,
        "head": git(ROOT, "rev-parse", "HEAD"),
        "tree": git(ROOT, "rev-parse", "HEAD^{tree}"),
        "parent": git(ROOT, "rev-parse", "HEAD^"),
    },
    "cases": cases,
    "invalid_total": len(invalid),
    "invalid_rejected": sum(row["observed"] == "REJECT" for row in invalid),
    "unsafe_accepts": unsafe,
    "controls_total": len(controls),
    "controls_accepted": sum(row["observed"] == "ACCEPT" for row in controls),
    "false_rejects": false_rejects,
    "decision": "REJECT" if unsafe or false_rejects else "PASS",
    "scope": "software provenance conformance only; no scientific or physical certification",
}
print(json.dumps(out, sort_keys=True, indent=2))
