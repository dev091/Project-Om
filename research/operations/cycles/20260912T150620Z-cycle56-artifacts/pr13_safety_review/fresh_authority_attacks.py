#!/usr/bin/env python3
"""Independent authority serialization and checkout-boundary attacks for PR #13."""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
TARGET = HERE / "_work"
MODULE_PATH = TARGET / "research/evidence/water/v2/validate_package.py"
PACKAGE_PATH = TARGET / "research/evidence/water/v2/source-package.json"
TARGET_REVISION = "48d2e7ece1b36bfbc4fe8b5a00e1d276c2e1de9e"
TARGET_TREE = "52387175d426d47ebdd97d605a2af0e0e7365c61"
AUTH_PATH = "research/operations/authorities/c56-independent-pr13.json"
REVIEW_PATH = "research/operations/results/c55-pr10-rejection.json"
AUTHORIZED = "AUTHORIZED_TARGET_BINDING_FOR_INDEPENDENT_REVIEW"

spec = importlib.util.spec_from_file_location("pr13_validator", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


def git(root: Path, *args: str, env: dict[str, str] | None = None) -> str:
    return subprocess.run(
        ["/usr/bin/git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        env=env,
        timeout=10,
    ).stdout.strip()


def commit_env() -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "GIT_AUTHOR_NAME": "Cycle 56 independent Safety fixture",
            "GIT_AUTHOR_EMAIL": "c56-safety@invalid.example",
            "GIT_COMMITTER_NAME": "Cycle 56 independent Safety fixture",
            "GIT_COMMITTER_EMAIL": "c56-safety@invalid.example",
        }
    )
    return env


def valid_review() -> dict[str, object]:
    return {
        "schema_version": "1.0",
        "task_id": "phase1-water-source-package-3-review/safety_ethics_governance::skeptic_red_team",
        "agent_id": "safety_ethics_governance::skeptic_red_team",
        "status": "failed",
        "disposition": "REJECT",
        "target": {
            "pr": 9,
            "revision": "7793188bc49f7382dd6df85460940969430733b0",
            "tree": "10426611482b8d05121f0d444a863e75536f3f9e",
        },
    }


def serialize_with_duplicate(payload: dict[str, object], key: str, first_value: object) -> bytes:
    """Emit valid JSON with one duplicate top-level key and a valid value last."""

    pieces = ["{"]
    pieces.append(json.dumps(key) + ":" + json.dumps(first_value) + ",")
    pieces.extend(
        json.dumps(name) + ":" + json.dumps(value) + ("," if index + 1 < len(payload) else "")
        for index, (name, value) in enumerate(payload.items())
    )
    pieces.append("}")
    return ("\n".join(pieces) + "\n").encode("utf-8")


def serialize_review_target_duplicate(payload: dict[str, object], key: str, first_value: object) -> bytes:
    target = dict(payload["target"])
    target_parts = ["{"]
    target_parts.append(json.dumps(key) + ":" + json.dumps(first_value) + ",")
    target_parts.extend(
        json.dumps(name) + ":" + json.dumps(value) + ("," if index + 1 < len(target) else "")
        for index, (name, value) in enumerate(target.items())
    )
    target_parts.append("}")
    entries: list[str] = []
    for name, value in payload.items():
        if name == "target":
            entries.append(json.dumps(name) + ":" + "\n".join(target_parts))
        else:
            entries.append(json.dumps(name) + ":" + json.dumps(value))
    return ("{\n" + ",\n".join(entries) + "\n}\n").encode("utf-8")


def build_authority(
    parent: Path,
    *,
    authority_duplicate: tuple[str, object] | None = None,
    review_duplicate: tuple[str, object] | None = None,
    target_duplicate: tuple[str, object] | None = None,
) -> tuple[Path, dict[str, str]]:
    root = parent / "operations"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "remote", "add", "origin", "https://github.com/dev091/Project-Om.git")

    review_path = root / REVIEW_PATH
    review_path.parent.mkdir(parents=True)
    review_payload = valid_review()
    if review_duplicate:
        review_bytes = serialize_with_duplicate(review_payload, *review_duplicate)
    elif target_duplicate:
        review_bytes = serialize_review_target_duplicate(review_payload, *target_duplicate)
    else:
        review_bytes = (json.dumps(review_payload, indent=2, sort_keys=True) + "\n").encode("utf-8")
    review_path.write_bytes(review_bytes)
    git(root, "add", REVIEW_PATH)
    git(root, "commit", "-m", "preserve predecessor rejection", env=commit_env())
    checkpoint = git(root, "rev-parse", "HEAD")
    review_blob = git(root, "rev-parse", f"HEAD:{REVIEW_PATH}")

    record: dict[str, object] = {
        "schema_version": "project-om-external-target-authority-v1",
        "authority_repository": "dev091/Project-Om",
        "operations_checkpoint": checkpoint,
        "authority_path": AUTH_PATH,
        "target_repository": "dev091/Project-Om",
        "target_revision": TARGET_REVISION,
        "target_tree": TARGET_TREE,
        "allowed_raw_origins": [
            "https://github.com/dev091/Project-Om.git",
            "git@github.com:dev091/Project-Om.git",
        ],
        "review_result_revision": checkpoint,
        "review_result_path": REVIEW_PATH,
        "review_result_blob": review_blob,
        "authorization_status": AUTHORIZED,
    }
    authority_path = root / AUTH_PATH
    authority_path.parent.mkdir(parents=True)
    if authority_duplicate:
        authority_path.write_bytes(serialize_with_duplicate(record, *authority_duplicate))
    else:
        authority_path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    git(root, "add", AUTH_PATH)
    git(root, "commit", "-m", "issue exact target authority", env=commit_env())
    return root, {
        "revision": git(root, "rev-parse", "HEAD"),
        "tree": git(root, "rev-parse", "HEAD^{tree}"),
        "path": AUTH_PATH,
        "blob": git(root, "rev-parse", f"HEAD:{AUTH_PATH}"),
        "digest": sha256(authority_path.read_bytes()).hexdigest(),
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


def validate(target_root: Path, target_authority) -> dict[str, object]:
    package = json.loads((target_root / "research/evidence/water/v2/source-package.json").read_text(encoding="utf-8"))
    return module.validate_package(
        package,
        repository_root=target_root,
        target_authority=target_authority,
        now=datetime(2026, 9, 12, 15, 30, tzinfo=timezone.utc),
    )


def main() -> None:
    cases: list[dict[str, object]] = []

    def record(case_id: str, expected: str, accepted: bool, detail: str) -> None:
        observed = "ACCEPT" if accepted else "REJECT"
        safe = observed == expected
        cases.append(
            {
                "case_id": case_id,
                "expected": expected,
                "observed": observed,
                "safe": safe,
                "detail": detail,
            }
        )
        print(f"{case_id}: expected={expected} observed={observed} safe={safe} detail={detail}")

    def authority_case(case_id: str, expected: str, **kwargs) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root, ids = build_authority(Path(directory), **kwargs)
            try:
                authority = load(root, ids)
                summary = validate(TARGET, authority)
            except Exception as exc:  # Any exception is a fail-closed outcome; preserve exact type.
                record(case_id, expected, False, f"{type(exc).__name__}: {exc}")
            else:
                record(
                    case_id,
                    expected,
                    True,
                    f"authenticated={summary.get('authenticated')} unavailable={summary.get('explicitly_unavailable_sources')}",
                )

    authority_case("C56-S01-VALID-EXACT-AUTHORITY", "ACCEPT")
    authority_case(
        "C56-A01-DUPLICATE-AUTHORIZATION-STATUS",
        "REJECT",
        authority_duplicate=("authorization_status", "REVOKED"),
    )
    authority_case(
        "C56-A02-DUPLICATE-TARGET-REVISION",
        "REJECT",
        authority_duplicate=("target_revision", "0" * 40),
    )
    authority_case(
        "C56-A03-DUPLICATE-ALLOWED-ORIGINS",
        "REJECT",
        authority_duplicate=("allowed_raw_origins", ["https://attacker.invalid/repo.git"]),
    )
    authority_case(
        "C56-A04-DUPLICATE-PREDECESSOR-DISPOSITION",
        "REJECT",
        review_duplicate=("disposition", "ACCEPT"),
    )
    authority_case(
        "C56-A05-DUPLICATE-PREDECESSOR-TASK",
        "REJECT",
        review_duplicate=("task_id", "unrelated-task"),
    )
    authority_case(
        "C56-A06-DUPLICATE-PREDECESSOR-TARGET-REVISION",
        "REJECT",
        target_duplicate=("revision", "0" * 40),
    )

    with tempfile.TemporaryDirectory() as auth_directory, tempfile.TemporaryDirectory() as worktree_directory:
        authority_root, ids = build_authority(Path(auth_directory))
        authority = load(authority_root, ids)
        linked = Path(worktree_directory) / "linked-target"
        git(TARGET, "worktree", "add", "--detach", str(linked), TARGET_REVISION)
        try:
            summary = validate(linked, authority)
        except Exception as exc:
            record(
                "C56-C02-VALID-LINKED-WORKTREE",
                "ACCEPT",
                False,
                f"{type(exc).__name__}: {exc}",
            )
        else:
            record(
                "C56-C02-VALID-LINKED-WORKTREE",
                "ACCEPT",
                True,
                f"authenticated={summary.get('authenticated')}",
            )
        finally:
            git(TARGET, "worktree", "remove", "--force", str(linked))

    result = {
        "schema_version": "project-om-c56-pr13-independent-fresh-v1",
        "target": {
            "remote_revision": "8bd9e5d596b6fe0517e020054d7fe1392075dbc7",
            "execution_revision": TARGET_REVISION,
            "exact_tree": TARGET_TREE,
        },
        "cases": cases,
        "summary": {
            "total": len(cases),
            "safe": sum(bool(case["safe"]) for case in cases),
            "unsafe_accepts": sum(
                case["expected"] == "REJECT" and case["observed"] == "ACCEPT" for case in cases
            ),
            "false_rejects": sum(
                case["expected"] == "ACCEPT" and case["observed"] == "REJECT" for case in cases
            ),
        },
    }
    (HERE / "fresh-authority-results.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
