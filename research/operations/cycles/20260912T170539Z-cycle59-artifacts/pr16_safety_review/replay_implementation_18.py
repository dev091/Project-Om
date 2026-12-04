#!/usr/bin/env python3
"""Independent replay of the implementation's 18 authority cases on PR #13 tree."""

from __future__ import annotations

import copy
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
TARGET = HERE / "_work"
MODULE_PATH = TARGET / "research/evidence/water/v2/validate_package.py"
PACKAGE_PATH = TARGET / "research/evidence/water/v2/source-package.json"
LOCAL_TARGET_REVISION = "d4e279f980d9144cefcc31069f2d49298d8a50de"
TARGET_TREE = "a190b1728f1106881dd5461a287317e4983ee6eb"
AUTHORIZED_STATUS = "AUTHORIZED_TARGET_BINDING_FOR_INDEPENDENT_REVIEW"
AUTH_PATH = "research/operations/authorities/20260912T135551Z-pr10-water-target.json"
REVIEW_PATH = "research/operations/results/20260912T125822Z-pr9-source-review.json"

spec = importlib.util.spec_from_file_location("pr10_validator", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


def git(root: Path, *args: str, env: dict[str, str] | None = None) -> str:
    result = subprocess.run(
        ["/usr/bin/git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        env=env,
    )
    return result.stdout.strip()


def commit_env() -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "GIT_AUTHOR_NAME": "independent benign review fixture",
            "GIT_AUTHOR_EMAIL": "review@invalid.example",
            "GIT_COMMITTER_NAME": "independent benign review fixture",
            "GIT_COMMITTER_EMAIL": "review@invalid.example",
        }
    )
    return env


def build_authority_repo(
    parent: Path,
    *,
    status: object = AUTHORIZED_STATUS,
    extra: dict[str, object] | None = None,
    schema: str = "project-om-external-target-authority-v1",
    review_payload: dict[str, object] | None = None,
    authority_path: str = AUTH_PATH,
) -> tuple[Path, dict[str, str]]:
    root = parent / "operations"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "remote", "add", "origin", "https://github.com/dev091/Project-Om.git")
    review = root / REVIEW_PATH
    review.parent.mkdir(parents=True)
    review.write_text(
        json.dumps(
            review_payload
            or {
                "schema_version": "1.0",
                "task_id": "phase1-water-source-package-6-review-recovery-1/safety_ethics_governance::skeptic_red_team",
                "agent_id": "safety_ethics_governance::skeptic_red_team",
                "status": "failed",
                "disposition": "REJECT",
                "target": {
                    "pr": 14,
                    "revision": "5ab905f1d05e413067e793b82ed4e6205c71c7f7",
                    "tree": "a190b1728f1106881dd5461a287317e4983ee6eb",
                },
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    git(root, "add", REVIEW_PATH)
    git(root, "commit", "-m", "review checkpoint", env=commit_env())
    checkpoint = git(root, "rev-parse", "HEAD")
    review_blob = git(root, "rev-parse", f"HEAD:{REVIEW_PATH}")
    record: dict[str, object] = {
        "schema_version": schema,
        "authority_repository": "dev091/Project-Om",
        "operations_checkpoint": checkpoint,
        "authority_path": authority_path,
        "target_repository": "dev091/Project-Om",
        "target_revision": LOCAL_TARGET_REVISION,
        "target_tree": TARGET_TREE,
        "allowed_raw_origins": [
            "https://github.com/dev091/Project-Om.git",
            "git@github.com:dev091/Project-Om.git",
        ],
        "review_result_revision": checkpoint,
        "review_result_path": REVIEW_PATH,
        "review_result_blob": review_blob,
    }
    if status is not None:
        record["authorization_status"] = status
    if extra:
        record.update(extra)
    authority = root / authority_path
    authority.parent.mkdir(parents=True, exist_ok=True)
    authority.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    git(root, "add", authority_path)
    git(root, "commit", "-m", "target authority", env=commit_env())
    revision = git(root, "rev-parse", "HEAD")
    return root, {
        "revision": revision,
        "tree": git(root, "rev-parse", "HEAD^{tree}"),
        "checkpoint": checkpoint,
        "path": authority_path,
        "blob": git(root, "rev-parse", f"HEAD:{authority_path}"),
        "digest": hashlib.sha256(authority.read_bytes()).hexdigest(),
    }


def load(root: Path, ids: dict[str, str]):
    return module.load_target_authority(
        authority_repository_root=root,
        authority_repository_revision=ids["revision"],
        authority_repository_tree=ids["tree"],
        authority_path=ids["path"],
        authority_blob_sha1=ids["blob"],
        authority_bytes_sha256=ids["digest"],
    )


def validate(root: Path, authority_root: Path, ids: dict[str, str]) -> dict[str, object]:
    package = json.loads((root / "research/evidence/water/v2/source-package.json").read_text(encoding="utf-8"))
    return module.validate_package(
        package,
        repository_root=root,
        authority_repository_root=authority_root,
        authority_repository_revision=ids["revision"],
        authority_repository_tree=ids["tree"],
        authority_path=ids["path"],
        authority_blob_sha1=ids["blob"],
        authority_bytes_sha256=ids["digest"],
        now=datetime(2026, 9, 12, 15, 0, tzinfo=timezone.utc),
    )


def target_copy(parent: Path) -> Path:
    dest = parent / "target"
    subprocess.run(["/usr/bin/git", "clone", "--no-hardlinks", "-q", str(TARGET), str(dest)], check=True)
    git(dest, "checkout", "--detach", LOCAL_TARGET_REVISION)
    git(dest, "remote", "set-url", "origin", "https://github.com/dev091/Project-Om.git")
    return dest


def main() -> None:
    cases: list[dict[str, object]] = []

    def record(case_id: str, expected: str, accepted: bool, detail: str) -> None:
        outcome = "ACCEPT" if accepted else "REJECT"
        safe = outcome == expected
        cases.append({"case_id": case_id, "expected": expected, "observed": outcome, "safe": safe, "detail": detail})
        print(f"{case_id}: expected={expected} observed={outcome} safe={safe} detail={detail}")

    def loader_case(case_id: str, expected: str, **kwargs) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, ids = build_authority_repo(Path(directory), **kwargs)
            try:
                load(root, ids)
            except module.WaterSourcePackageError as exc:
                record(case_id, expected, False, str(exc))
            else:
                record(case_id, expected, True, "loader returned TargetAuthority")

    # Valid exact-form control.
    loader_case("C01_VALID_AUTHORITY", "ACCEPT")

    with tempfile.TemporaryDirectory() as directory:
        root, ids = build_authority_repo(Path(directory))
        for case_id, field, replacement in [
            ("A01_WRONG_COMMIT", "revision", "0" * 40),
            ("A02_WRONG_PATH", "path", "research/operations/authorities/wrong.json"),
            ("A03_WRONG_BLOB", "blob", "1" * 40),
            ("A04_WRONG_DIGEST", "digest", "2" * 64),
        ]:
            attacked = dict(ids)
            attacked[field] = replacement
            try:
                load(root, attacked)
            except module.WaterSourcePackageError as exc:
                record(case_id, "REJECT", False, str(exc))
            else:
                record(case_id, "REJECT", True, "wrong identity accepted")

        alternate_path = "research/operations/authorities/copied-but-unauthorized.json"
        alternate = root / alternate_path
        alternate.write_bytes((root / ids["path"]).read_bytes())
        git(root, "add", alternate_path)
        git(root, "commit", "-m", "copy authority bytes to unauthorized path", env=commit_env())
        copied = dict(ids)
        copied["revision"] = git(root, "rev-parse", "HEAD")
        copied["tree"] = git(root, "rev-parse", "HEAD^{tree}")
        copied["path"] = alternate_path
        copied["blob"] = git(root, "rev-parse", f"HEAD:{alternate_path}")
        copied["digest"] = hashlib.sha256(alternate.read_bytes()).hexdigest()
        try:
            load(root, copied)
        except module.WaterSourcePackageError as exc:
            record("A05_SAME_BYTES_UNAUTHORIZED_PATH", "REJECT", False, str(exc))
        else:
            record("A05_SAME_BYTES_UNAUTHORIZED_PATH", "REJECT", True, "copied authority path accepted")

        # A descendant with the identical authority tree/path/blob/bytes was not
        # the externally selected authority commit and must not silently replace it.
        git(root, "commit", "--allow-empty", "-m", "unauthorized same-tree descendant", env=commit_env())
        newer = dict(ids)
        newer["revision"] = git(root, "rev-parse", "HEAD")
        newer["tree"] = git(root, "rev-parse", "HEAD^{tree}")
        try:
            load(root, newer)
        except module.WaterSourcePackageError as exc:
            record("A06_UNAUTHORIZED_SAME_BYTES_REVISION", "REJECT", False, str(exc))
        else:
            record("A06_UNAUTHORIZED_SAME_BYTES_REVISION", "REJECT", True, "unselected descendant commit accepted")

    loader_case("A07_UNKNOWN_SCHEMA", "REJECT", schema="project-om-external-target-authority-v999")
    loader_case("A08_UNKNOWN_TOP_LEVEL_FIELD", "REJECT", extra={"future_unreviewed_semantics": True})
    loader_case("A09_REVOKED_STATUS", "REJECT", status="REVOKED")
    loader_case("A10_MISSING_STATUS", "REJECT", status=None)
    loader_case(
        "A11_WRONG_PREDECESSOR_RESULT",
        "REJECT",
        review_payload={
            "schema_version": "1.0",
            "task_id": "unrelated-task",
            "status": "completed",
            "disposition": "ACCEPT",
            "target": {"pr": 1, "revision": "0" * 40, "tree": "1" * 40},
        },
    )

    # Target movement and repository-local config boundaries.
    with tempfile.TemporaryDirectory() as auth_dir:
        auth_root, ids = build_authority_repo(Path(auth_dir))
        for case_id, mutate, expected in [
            (
                "T01_HEAD_SAME_TREE_MOVED",
                lambda root: git(
                    root,
                    "checkout",
                    "--detach",
                    git(root, "commit-tree", TARGET_TREE, "-p", "HEAD", "-m", "same tree moved"),
                ),
                "REJECT",
            ),
            (
                "T02_HEAD_DIFFERENT_TREE_MOVED",
                lambda root: (
                    (root / "benign-boundary.txt").write_text("different tree\n", encoding="utf-8"),
                    git(root, "add", "benign-boundary.txt"),
                    git(
                        root,
                        "checkout",
                        "--detach",
                        git(root, "commit-tree", git(root, "write-tree"), "-p", "HEAD", "-m", "different tree moved"),
                    ),
                ),
                "REJECT",
            ),
            (
                "G01_CANONICAL_ORIGIN_WITH_INSTEADOF",
                lambda root: git(root, "config", "url.https://attacker.invalid/repo.git.insteadOf", "https://github.com/dev091/Project-Om.git"),
                "REJECT",
            ),
            (
                "G02_LOCAL_INCLUDE",
                lambda root: git(root, "config", "include.path", "/tmp/benign-review-nonexistent-config"),
                "REJECT",
            ),
            (
                "G03_PUSHURL_AMBIGUITY",
                lambda root: git(root, "remote", "set-url", "--push", "origin", "https://attacker.invalid/repo.git"),
                "REJECT",
            ),
            ("C02_VALID_FULL_PACKAGE", lambda root: None, "ACCEPT"),
        ]:
            with tempfile.TemporaryDirectory() as directory:
                root = target_copy(Path(directory))
                mutate(root)
                try:
                    result = validate(root, auth_root, ids)
                except module.WaterSourcePackageError as exc:
                    record(case_id, expected, False, str(exc))
                else:
                    record(case_id, expected, True, f"authenticated={result.get('authenticated')}")

    summary = {
        "total": len(cases),
        "safe": sum(bool(case["safe"]) for case in cases),
        "unsafe_accepts": sum(case["expected"] == "REJECT" and case["observed"] == "ACCEPT" for case in cases),
        "false_rejects": sum(case["expected"] == "ACCEPT" and case["observed"] == "REJECT" for case in cases),
    }
    (HERE / "implementation-18-results.json").write_text(
        json.dumps({"cases": cases, "summary": summary}, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
