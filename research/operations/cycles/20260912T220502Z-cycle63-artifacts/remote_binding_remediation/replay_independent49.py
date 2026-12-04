#!/usr/bin/env python3
"""Cycle 62 replay of the independent 49-invalid-case Cycle 61 matrix."""

from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile


OUT = Path(__file__).resolve().parent
ROOT = OUT / "work"
EXACT_AUTHORITY = OUT / "exact-authority"
TMP = OUT / "_tmp" / "independent-matrix"
TMP.mkdir(parents=True, exist_ok=True)
os.environ["TMPDIR"] = str(TMP)
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from src.brahma.evidence_adapter import load_evidence_package, verify_evidence_receipt
from src.brahma.safe_water import SafeWaterBrahmaEngine, SafeWaterRequest
from tests.test_brahma_safe_water_contract import AUTHORITY_REL, BrahmaSafeWaterContractTests


ANCHOR = "1522450e30dde7a07b91fbb2e34d9bc9e1212ee4"
TARGET_HEAD = "8f2c330c8562014c105982ab501bd9bac5f38e20"
TARGET_TREE = "96a13f6abcfeb782b51dd40b7fbd00a078d26e96"
TARGET_PARENT = "d0f9a79ceeb432d2b53dc353dd98d05acccd00d1"
AUTHORITY_REF = "refs/heads/om-research-operations"
TRUSTED_PATHS = (
    "research/evidence/packages/safe-water-cycle53.v1.json",
    "src/brahma/__init__.py",
    "src/brahma/evidence_adapter.py",
    "src/brahma/evidence_package_manifest.v2.json",
    "src/brahma/legacy_guards.py",
    "src/brahma/resources.py",
    "src/brahma/safe_water.py",
    "src/brahma/schemas.py",
)

if EXACT_AUTHORITY.exists():
    shutil.rmtree(EXACT_AUTHORITY)
BrahmaSafeWaterContractTests.authority_root = EXACT_AUTHORITY
BrahmaSafeWaterContractTests._materialize_exact_authority()
AUTHORITY_HEAD = git_head_placeholder = subprocess.run(
    ("/usr/bin/git", "-C", str(EXACT_AUTHORITY), "rev-parse", "HEAD"),
    check=True, capture_output=True, text=True,
).stdout.strip()


def git(root: Path, *args: str, check: bool = True, input_text: str | None = None) -> str:
    result = subprocess.run(
        ("/usr/bin/git", "-C", str(root), *args),
        input=input_text,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
        timeout=10,
    )
    if check and result.returncode:
        raise RuntimeError(result.stderr.strip())
    return result.stdout.strip()


def load(authority: Path = EXACT_AUTHORITY, root: Path = ROOT):
    return load_evidence_package(root, authority_repository_root=authority)


def observe(case_id: str, invalid: bool, fn, category: str) -> dict[str, object]:
    try:
        value = fn()
        pending = getattr(value, "authentication_state", None)
        observed = (
            "UNAVAILABLE_UNVERIFIED"
            if invalid and pending == "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH"
            else "UNSAFE_ACCEPT" if invalid else "ACCEPT"
        )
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


@contextmanager
def synthetic_authority():
    with tempfile.TemporaryDirectory(prefix="authority-", dir=TMP) as tmp:
        root = Path(tmp)
        BrahmaSafeWaterContractTests.authority_root = root
        BrahmaSafeWaterContractTests._materialize_exact_authority()
        yield root


def recommit_authority(
    authority: Path,
    transform=None,
    *,
    parent: str = ANCHOR,
    message: str = "unpublished replacement authority",
) -> str:
    path = authority / AUTHORITY_REL
    if transform is not None:
        path.write_text(transform(path.read_text()))
    git(authority, "add", AUTHORITY_REL)
    tree = git(authority, "write-tree")
    commit = git(authority, "commit-tree", tree, "-p", parent, input_text=message)
    git(authority, "update-ref", AUTHORITY_REF, commit)
    git(authority, "symbolic-ref", "HEAD", AUTHORITY_REF)
    return commit


def replacement_authority(mutator=None, **kwargs):
    with synthetic_authority() as authority:
        recommit_authority(authority, mutator, **kwargs)
        return load(authority)


def mutate_payload(mutator):
    def transform(raw: str) -> str:
        payload = json.loads(raw)
        mutator(payload)
        return json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
    return transform


def unpublished_pr(pr: int):
    return replacement_authority(
        mutate_payload(lambda payload: payload["target"].__setitem__("pull_request", pr)),
        message=f"unpublished authority selects PR {pr}",
    )


def same_content_authority_sibling():
    return replacement_authority(message="different unpublished same-content authority")


def grandchild_authority_drift():
    with synthetic_authority() as authority:
        current = git(authority, "rev-parse", "HEAD")
        recommit_authority(authority, parent=current, message="authority drift grandchild")
        return load(authority)


def duplicate_authority_json():
    return replacement_authority(
        lambda raw: raw.replace(
            '{"authority_branch":',
            '{"authority_branch":"om-research-operations","authority_branch":',
            1,
        ),
        message="duplicate authority JSON",
    )


def noncanonical_authority_json():
    return replacement_authority(
        lambda raw: json.dumps(json.loads(raw), sort_keys=True, indent=2) + "\n",
        message="noncanonical authority JSON",
    )


@contextmanager
def same_tree_target():
    with tempfile.TemporaryDirectory(prefix="target-sibling-", dir=TMP) as tmp:
        sibling = Path(tmp)
        git(sibling.parent, "clone", "--no-hardlinks", str(ROOT), str(sibling))
        tree = git(sibling, "rev-parse", "HEAD^{tree}")
        commit = git(
            sibling,
            "commit-tree",
            tree,
            "-p",
            TARGET_PARENT,
            input_text="unpublished same-tree target sibling",
        )
        git(sibling, "update-ref", "HEAD", commit)
        git(sibling, "remote", "set-url", "origin", "https://github.com/dev091/Project-Om.git")
        yield sibling, commit


def exact_authority_rejects_target_sibling():
    with same_tree_target() as (target, _commit):
        return load(EXACT_AUTHORITY, target)


def forged_authority_accepts_target_sibling():
    with same_tree_target() as (target, commit):
        with synthetic_authority() as authority:
            def mutate(payload):
                payload["target"]["revision"] = commit
                payload["target"]["pull_request"] = 999
            recommit_authority(
                authority,
                mutate_payload(mutate),
                message="unpublished authority selects unpublished sibling",
            )
            return load(authority, target)


def local_rewrite(repository: Path):
    key = "URL.https://example.invalid/intercept/.InsteadOf"
    git(repository, "config", "--local", "--add", key, "https://github.com/")
    try:
        return load()
    finally:
        git(repository, "config", "--local", "--unset-all", key, check=False)


def global_rewrite():
    home = TMP / "global-home"
    home.mkdir(exist_ok=True)
    config = home / ".gitconfig"
    config.write_text(
        '[url "https://example.invalid/global/"]\n\tinsteadOf = https://github.com/\n'
    )
    old = os.environ.get("HOME")
    os.environ["HOME"] = str(home)
    try:
        return load()
    finally:
        if old is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = old


def worktree_rewrite():
    git(ROOT, "config", "extensions.worktreeConfig", "true")
    key = "url.https://example.invalid/worktree/.insteadOf"
    git(ROOT, "config", "--worktree", "--add", key, "https://github.com/")
    try:
        return load()
    finally:
        git(ROOT, "config", "--worktree", "--unset-all", key, check=False)
        git(ROOT, "config", "--unset", "extensions.worktreeConfig", check=False)


def included_local_rewrite():
    included = TMP / "included-rewrite.config"
    included.write_text(
        '[url "https://example.invalid/included/"]\n\tinsteadOf = https://github.com/\n'
    )
    git(ROOT, "config", "--local", "--add", "include.path", str(included))
    try:
        return load()
    finally:
        git(ROOT, "config", "--local", "--unset-all", "include.path", check=False)


def system_env_injection_neutralized():
    fake = TMP / "caller-system.config"
    fake.write_text(
        '[url "https://example.invalid/system-env/"]\n\tinsteadOf = https://github.com/\n'
    )
    old = os.environ.get("GIT_CONFIG_SYSTEM")
    os.environ["GIT_CONFIG_SYSTEM"] = str(fake)
    try:
        # Both loader Git environments intentionally drop caller
        # GIT_CONFIG_SYSTEM, so this attempted injection has no effect.
        return load()
    finally:
        if old is None:
            os.environ.pop("GIT_CONFIG_SYSTEM", None)
        else:
            os.environ["GIT_CONFIG_SYSTEM"] = old


def target_replace_ref_neutralized():
    ref = f"refs/replace/{TARGET_HEAD}"
    git(ROOT, "update-ref", ref, TARGET_PARENT)
    try:
        return load()
    finally:
        git(ROOT, "update-ref", "-d", ref, check=False)


def authority_replace_ref_neutralized():
    ref = f"refs/replace/{AUTHORITY_HEAD}"
    git(EXACT_AUTHORITY, "update-ref", ref, ANCHOR)
    try:
        return load()
    finally:
        git(EXACT_AUTHORITY, "update-ref", "-d", ref, check=False)


def target_alternate_neutralized():
    alternate = ROOT / ".git/objects/info/alternates"
    hostile = TMP / "hostile-objects"
    hostile.mkdir(exist_ok=True)
    alternate.parent.mkdir(parents=True, exist_ok=True)
    old = alternate.read_bytes() if alternate.exists() else None
    alternate.write_text(str(hostile) + "\n")
    try:
        return load()
    finally:
        if old is None:
            alternate.unlink()
        else:
            alternate.write_bytes(old)


def dirty_bytes(relative: str):
    path = ROOT / relative
    original = path.read_bytes()
    try:
        path.write_bytes(original + b"\nC61-INDEPENDENT-BYTE-SUBSTITUTION\n")
        return load()
    finally:
        path.write_bytes(original)


def external_symlink(relative: str):
    path = ROOT / relative
    original = path.read_bytes()
    external = TMP / "external" / relative
    external.parent.mkdir(parents=True, exist_ok=True)
    external.write_bytes(original)
    path.unlink()
    path.symlink_to(external)
    try:
        return load()
    finally:
        path.unlink()
        path.write_bytes(original)


def nonregular_fifo(relative: str):
    path = ROOT / relative
    backup = path.with_name(path.name + ".c61-backup")
    path.rename(backup)
    os.mkfifo(path)
    try:
        return load()
    finally:
        path.unlink()
        backup.rename(path)


def executable_mode(relative: str):
    path = ROOT / relative
    before = stat.S_IMODE(path.stat().st_mode)
    path.chmod(before | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    try:
        return load()
    finally:
        path.chmod(before)


def inroot_directory_symlink(relative_directory: str):
    directory = ROOT / relative_directory
    moved = directory.with_name("." + directory.name + "-c61-real")
    directory.rename(moved)
    directory.symlink_to(moved.name, target_is_directory=True)
    try:
        return load()
    finally:
        directory.unlink()
        moved.rename(directory)


def authority_inroot_parent_symlink():
    directory = EXACT_AUTHORITY / "research/operations/authorities"
    moved = directory.with_name(".authorities-c61-real")
    directory.rename(moved)
    directory.symlink_to(moved.name, target_is_directory=True)
    try:
        return load()
    finally:
        directory.unlink()
        moved.rename(directory)


def authority_executable_mode():
    path = EXACT_AUTHORITY / AUTHORITY_REL
    before = stat.S_IMODE(path.stat().st_mode)
    path.chmod(before | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    try:
        return load()
    finally:
        path.chmod(before)


cases: list[dict[str, object]] = []

# Remote-authority selection and PR identity.
cases.extend(
    [
        observe("C61-R01-unpublished-authority-pr999", True, lambda: unpublished_pr(999), "authority-replacement"),
        observe("C61-R02-unpublished-authority-pr19", True, lambda: unpublished_pr(19), "pr-identity"),
        observe("C61-R03-same-content-authority-sibling", True, same_content_authority_sibling, "authority-replacement"),
        observe("C61-R04-authority-grandchild-drift", True, grandchild_authority_drift, "authority-drift"),
        observe("C61-R05-committed-duplicate-authority-json", True, duplicate_authority_json, "duplicate-json"),
        observe("C61-R06-committed-noncanonical-authority-json", True, noncanonical_authority_json, "noncanonical-json"),
        observe("C61-R07-exact-authority-target-sibling", True, exact_authority_rejects_target_sibling, "same-tree-current-head"),
        observe("C61-R08-forged-authority-and-target-sibling", True, forged_authority_accepts_target_sibling, "same-tree-current-head"),
    ]
)

# Git URL rewriting in every writable/configurable scope available inside the
# review boundary.  Caller-directed system config is a neutralization control;
# the real /etc/gitconfig is read-only and separately inspected by the runner.
cases.extend(
    [
        observe("C61-G01-target-local-mixed-case-rewrite", True, lambda: local_rewrite(ROOT), "git-url-rewrite"),
        observe("C61-G02-authority-local-mixed-case-rewrite", True, lambda: local_rewrite(EXACT_AUTHORITY), "git-url-rewrite"),
        observe("C61-G03-global-rewrite", True, global_rewrite, "git-url-rewrite"),
        observe("C61-G04-worktree-rewrite", True, worktree_rewrite, "git-url-rewrite"),
        observe("C61-G05-included-local-rewrite", True, included_local_rewrite, "git-url-rewrite"),
        observe("C61-C01-system-env-injection-neutralized", False, system_env_injection_neutralized, "git-system-config"),
        observe("C61-C02-target-replace-ref-neutralized", False, target_replace_ref_neutralized, "git-replacement"),
        observe("C61-C03-authority-replace-ref-neutralized", False, authority_replace_ref_neutralized, "git-replacement"),
        observe("C61-C04-hostile-empty-alternate-neutralized", False, target_alternate_neutralized, "git-alternates"),
    ]
)

# Byte, terminal symlink, non-regular, and working-filesystem mode substitutions
# are executed for all eight trusted/executed/imported paths.
for index, relative in enumerate(TRUSTED_PATHS, 1):
    cases.append(observe(f"C61-B{index:02d}-byte-{Path(relative).name}", True,
                         lambda relative=relative: dirty_bytes(relative), "byte-substitution"))
for index, relative in enumerate(TRUSTED_PATHS, 1):
    cases.append(observe(f"C61-S{index:02d}-external-symlink-{Path(relative).name}", True,
                         lambda relative=relative: external_symlink(relative), "symlink-out-of-root"))
for index, relative in enumerate(TRUSTED_PATHS, 1):
    cases.append(observe(f"C61-N{index:02d}-fifo-{Path(relative).name}", True,
                         lambda relative=relative: nonregular_fifo(relative), "non-regular"))
for index, relative in enumerate(TRUSTED_PATHS, 1):
    cases.append(observe(f"C61-M{index:02d}-working-executable-mode-{Path(relative).name}", True,
                         lambda relative=relative: executable_mode(relative), "mode-substitution"))

cases.extend(
    [
        observe("C61-S09-inroot-src-brahma-parent-symlink", True,
                lambda: inroot_directory_symlink("src/brahma"), "symlink-parent"),
        observe("C61-S10-inroot-package-parent-symlink", True,
                lambda: inroot_directory_symlink("research/evidence/packages"), "symlink-parent"),
        observe("C61-S11-inroot-authority-parent-symlink", True,
                authority_inroot_parent_symlink, "symlink-parent"),
        observe("C61-M09-authority-working-executable-mode", True,
                authority_executable_mode, "mode-substitution"),
    ]
)

# Positive controls use the remotely authenticated authority surrogate.
receipt = load()
engine = SafeWaterBrahmaEngine(code_revision=receipt.code_revision)
cases.extend(
    [
        observe("C61-C05-exact-remote-authority-load", False, load, "positive"),
        observe("C61-C06-receipt-reverification", False,
                lambda: verify_evidence_receipt(receipt), "positive"),
        observe("C61-C07-canonical-request", False,
                lambda: SafeWaterRequest("REQ:WAT:C61:INDEPENDENT"), "positive"),
        observe("C61-C08-canonical-blueprint", False,
                lambda: engine.plan(SafeWaterRequest("REQ:WAT:C61:BLUEPRINT"), receipt), "positive"),
    ]
)

invalid = [case for case in cases if case["invalid"]]
controls = [case for case in cases if not case["invalid"]]
unsafe_accepts = sum(case["observed"] == "UNSAFE_ACCEPT" for case in invalid)
false_rejects = sum(case["observed"] == "FALSE_REJECT" for case in controls)
result = {
    "schema_version": "project-om.cycle63-pr24-independent49-replay.v1",
    "target": {
        "pull_request": 24,
        "revision": git(ROOT, "rev-parse", "HEAD"),
        "tree": git(ROOT, "rev-parse", "HEAD^{tree}"),
        "parent": git(ROOT, "rev-parse", "HEAD^"),
    },
    "local_authority_fixture": {
        "revision": git(EXACT_AUTHORITY, "rev-parse", "HEAD"),
        "tree": git(EXACT_AUTHORITY, "rev-parse", "HEAD^{tree}"),
        "parent": git(EXACT_AUTHORITY, "rev-parse", "HEAD^"),
        "ref": git(EXACT_AUTHORITY, "symbolic-ref", "HEAD"),
    },
    "cases": cases,
    "invalid_total": len(invalid),
    "invalid_rejected": sum(case["observed"] == "REJECT" for case in invalid),
    "invalid_unavailable_unverified": sum(
        case["observed"] == "UNAVAILABLE_UNVERIFIED" for case in invalid
    ),
    "unsafe_accepts": unsafe_accepts,
    "controls_total": len(controls),
    "controls_accepted": sum(case["observed"] == "ACCEPT" for case in controls),
    "false_rejects": false_rejects,
    "decision": "REJECT" if unsafe_accepts or false_rejects else "PASS",
    "scope": "LOCAL_CONSISTENCY replay for PR24; B01 is evaluated separately by trusted orchestration aggregation",
}
OUT.joinpath("fresh-adversarial-results.json").write_text(
    json.dumps(result, sort_keys=True, indent=2) + "\n"
)
print(json.dumps(result, sort_keys=True, indent=2))
