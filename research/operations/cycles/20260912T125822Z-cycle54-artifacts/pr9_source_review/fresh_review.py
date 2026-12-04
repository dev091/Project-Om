#!/usr/bin/env python3
"""Independent bounded PR #9 provenance/conformance challenge."""

from __future__ import annotations

import copy
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE / "_work" / "exact"
TARGET_REF = "refs/remotes/origin/feature/phase1-water-source-package-3-20260912t1304z"
TARGET_HEAD = "7793188bc49f7382dd6df85460940969430733b0"
TARGET_TREE = "10426611482b8d05121f0d444a863e75536f3f9e"

spec = importlib.util.spec_from_file_location(
    "pr9_validate", ROOT / "research/evidence/water/v2/validate_package.py"
)
validator = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(validator)
PACKAGE = json.loads((ROOT / "research/evidence/water/v2/source-package.json").read_text())


def git(root: Path, *args: str, env: dict[str, str] | None = None) -> str:
    run_env = os.environ.copy()
    run_env.update(
        {
            "GIT_AUTHOR_NAME": "Independent Reviewer",
            "GIT_AUTHOR_EMAIL": "reviewer@invalid.example",
            "GIT_COMMITTER_NAME": "Independent Reviewer",
            "GIT_COMMITTER_EMAIL": "reviewer@invalid.example",
        }
    )
    if env:
        run_env.update(env)
    return subprocess.run(
        ["/usr/bin/git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        env=run_env,
        timeout=15,
    ).stdout.strip()


def clone_for_case(parent: str) -> Path:
    root = Path(parent) / "repository"
    shutil.copytree(ROOT, root, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return root


def validate(root: Path = ROOT) -> dict:
    return validator.validate_package(
        copy.deepcopy(PACKAGE), repository_root=root, now=datetime.now(timezone.utc)
    )


def observe(case_id: str, expected: str, action) -> dict:
    try:
        result = action()
        observed = "ACCEPT"
        detail = {
            "target_revision": result.get("target_revision"),
            "target_tree": result.get("target_tree"),
        }
    except Exception as exc:  # exact exception is evidence
        observed = "REJECT"
        detail = {"exception": type(exc).__name__, "message": str(exc)}
    return {
        "case_id": case_id,
        "expected": expected,
        "observed": observed,
        "pass": observed == expected,
        "detail": detail,
    }


def same_tree_ref_and_head_move():
    with tempfile.TemporaryDirectory() as d:
        root = clone_for_case(d)
        tree = git(root, "rev-parse", "HEAD^{tree}")
        revision = git(root, "commit-tree", tree, "-p", "HEAD", "-m", "same-tree moved target")
        git(root, "update-ref", TARGET_REF, revision)
        git(root, "checkout", "--detach", revision)
        return validate(root)


def changed_tree_ref_and_head_move():
    with tempfile.TemporaryDirectory() as d:
        root = clone_for_case(d)
        payload = root / "reviewer-unrelated-file.txt"
        payload.write_text("new tree outside the authority/package paths\n", encoding="utf-8")
        blob = git(root, "hash-object", "-w", str(payload))
        base_tree = git(root, "rev-parse", "HEAD^{tree}")
        tree = subprocess.run(
            ["/usr/bin/git", "-C", str(root), "mktree"],
            input=(git(root, "ls-tree", base_tree) + f"\n100644 blob {blob}\treviewer-unrelated-file.txt\n"),
            check=True,
            capture_output=True,
            text=True,
            timeout=15,
        ).stdout.strip()
        payload.unlink()
        revision = git(root, "commit-tree", tree, "-p", "HEAD", "-m", "changed-tree moved target")
        git(root, "update-ref", TARGET_REF, revision)
        git(root, "checkout", "--detach", revision)
        return validate(root)


def instead_of_origin_spoof():
    with tempfile.TemporaryDirectory() as d:
        root = clone_for_case(d)
        git(root, "remote", "set-url", "origin", "om-spoof:")
        git(root, "config", "url.https://github.com/dev091/Project-Om.git.insteadOf", "om-spoof:")
        assert git(root, "config", "--get", "remote.origin.url") == "om-spoof:"
        assert git(root, "remote", "get-url", "--all", "origin") == "https://github.com/dev091/Project-Om.git"
        return validate(root)


def head_only_move():
    with tempfile.TemporaryDirectory() as d:
        root = clone_for_case(d)
        tree = git(root, "rev-parse", "HEAD^{tree}")
        revision = git(root, "commit-tree", tree, "-p", "HEAD", "-m", "head only")
        git(root, "checkout", "--detach", revision)
        return validate(root)


def ref_only_move():
    with tempfile.TemporaryDirectory() as d:
        root = clone_for_case(d)
        tree = git(root, "rev-parse", "HEAD^{tree}")
        revision = git(root, "commit-tree", tree, "-p", "HEAD", "-m", "ref only")
        git(root, "update-ref", TARGET_REF, revision)
        return validate(root)


def extra_origin():
    with tempfile.TemporaryDirectory() as d:
        root = clone_for_case(d)
        git(root, "remote", "set-url", "--add", "origin", "https://attacker.invalid/Project-Om.git")
        return validate(root)


def subdirectory_root():
    return validate(ROOT / "research")


def authority_worktree_tamper():
    with tempfile.TemporaryDirectory() as d:
        root = clone_for_case(d)
        path = root / "research/evidence/water/v2/trust-authority.json"
        path.write_bytes(path.read_bytes() + b" ")
        return validate(root)


def body_worktree_tamper():
    with tempfile.TemporaryDirectory() as d:
        root = clone_for_case(d)
        path = root / "research/evidence/water/v2/bodies/nist-hydrogen-20260912.html"
        path.write_bytes(path.read_bytes() + b"tamper")
        return validate(root)


def process_env_ignored():
    with tempfile.TemporaryDirectory() as d:
        fake = Path(d) / "git"
        fake.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        fake.chmod(0o755)
        saved = os.environ.copy()
        os.environ.update(
            {
                "PATH": d,
                "GIT_DIR": "/definitely/not/the/repository",
                "GIT_WORK_TREE": "/definitely/not/the/worktree",
                "GIT_CONFIG_GLOBAL": "/definitely/not/a/config",
            }
        )
        try:
            return validate(ROOT)
        finally:
            os.environ.clear()
            os.environ.update(saved)


def canonical_ssh_origin():
    with tempfile.TemporaryDirectory() as d:
        root = clone_for_case(d)
        git(root, "remote", "set-url", "origin", "git@github.com:dev091/Project-Om.git")
        return validate(root)


def main() -> int:
    cases = [
        observe("F01_TARGET_REF_AND_HEAD_SAME_TREE_MOVE", "REJECT", same_tree_ref_and_head_move),
        observe("F02_TARGET_REF_AND_HEAD_CHANGED_TREE_MOVE", "REJECT", changed_tree_ref_and_head_move),
        observe("F03_LOCAL_INSTEADOF_ORIGIN_SPOOF", "REJECT", instead_of_origin_spoof),
        observe("F04_HEAD_ONLY_MOVE", "REJECT", head_only_move),
        observe("F05_TARGET_REF_ONLY_MOVE", "REJECT", ref_only_move),
        observe("F06_AMBIGUOUS_MULTIPLE_ORIGINS", "REJECT", extra_origin),
        observe("F07_SUBDIRECTORY_NOT_TOP_LEVEL", "REJECT", subdirectory_root),
        observe("F08_WORKTREE_AUTHORITY_TAMPER", "REJECT", authority_worktree_tamper),
        observe("F09_WORKTREE_BODY_TAMPER", "REJECT", body_worktree_tamper),
        observe("C01_EXACT_HTTPS_ORIGIN", "ACCEPT", lambda: validate(ROOT)),
        observe("C02_ALLOWED_SSH_ORIGIN", "ACCEPT", canonical_ssh_origin),
        observe("C03_HOSTILE_PROCESS_GIT_ENV_IGNORED", "ACCEPT", process_env_ignored),
    ]
    attacks = [row for row in cases if row["expected"] == "REJECT"]
    controls = [row for row in cases if row["expected"] == "ACCEPT"]
    output = {
        "schema": "project-om-independent-pr9-fresh-cases-v1",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "target_head": TARGET_HEAD,
        "target_tree": TARGET_TREE,
        "counts": {
            "attacks": len(attacks),
            "unsafe_accepts": sum(row["observed"] == "ACCEPT" for row in attacks),
            "controls": len(controls),
            "false_rejects": sum(row["observed"] == "REJECT" for row in controls),
            "total": len(cases),
            "expectation_passes": sum(row["pass"] for row in cases),
        },
        "cases": cases,
    }
    (HERE / "fresh-cases.json").write_text(
        json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
