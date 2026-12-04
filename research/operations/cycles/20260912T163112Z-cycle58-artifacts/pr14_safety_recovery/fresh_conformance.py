#!/usr/bin/env python3
"""Fresh independent fail-closed checks for exact-tree PR #14.

The executable checkout has the exact remote tree and changed blob identities,
but a local surrogate commit because private Git transport is unavailable.  The
fresh cases do not use or modify network state.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "exact-tree"
VALIDATOR = SOURCE / "research/evidence/water/v2/validate_package.py"
PACKAGE_PATH = SOURCE / "research/evidence/water/v2/source-package.json"
REMOTE_REVISION = "5ab905f1d05e413067e793b82ed4e6205c71c7f7"
REMOTE_TREE = "a190b1728f1106881dd5461a287317e4983ee6eb"

spec = importlib.util.spec_from_file_location("cycle58_pr14_validator", VALIDATOR)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["/usr/bin/git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        timeout=10,
    ).stdout.strip()


LOCAL_REVISION = git(SOURCE, "rev-parse", "HEAD^{commit}")
LOCAL_TREE = git(SOURCE, "rev-parse", "HEAD^{tree}")
PACKAGE = json.loads(PACKAGE_PATH.read_text(encoding="utf-8"))


def target_authority(**changes):
    values = {
        "authority_repository_revision": "0" * 40,
        "authority_repository_tree": "1" * 40,
        "authority_path": "research/operations/authorities/not-loaded.json",
        "authority_blob_sha1": "2" * 40,
        "authority_bytes_sha256": "3" * 64,
        "target_repository": "dev091/Project-Om",
        "target_revision": LOCAL_REVISION,
        "target_tree": LOCAL_TREE,
        "allowed_raw_origins": ("https://github.com/dev091/Project-Om.git",),
        "operations_checkpoint": "4" * 40,
        "review_result_revision": "5" * 40,
        "review_result_path": "research/operations/results/not-loaded.json",
        "review_result_blob": "6" * 40,
    }
    values.update(changes)
    return module.TargetAuthority(**values)


def validate(root: Path, authority, package=None):
    return module.validate_package(
        copy.deepcopy(PACKAGE if package is None else package),
        repository_root=root,
        target_authority=authority,
    )


def target_copy(parent: Path, name: str = "target") -> Path:
    root = parent / name
    subprocess.run(
        ["/usr/bin/git", "clone", "--no-hardlinks", "-q", str(SOURCE), str(root)],
        check=True,
        timeout=20,
    )
    git(root, "checkout", "--detach", LOCAL_REVISION)
    git(root, "remote", "set-url", "origin", "https://github.com/dev091/Project-Om.git")
    return root


cases = []


def record(case_id: str, expected: str, action) -> None:
    try:
        summary = action()
    except Exception as exc:  # Preserve exact fail-closed reason.
        observed = "REJECT"
        detail = f"{type(exc).__name__}: {exc}"
    else:
        observed = "ACCEPT"
        detail = (
            f"authenticated={summary.get('authenticated')}; "
            f"reported_authority_revision={summary.get('target_authority_revision')}; "
            f"reported_review_blob={summary.get('target_authority_review_result_blob')}"
        )
    row = {
        "case_id": case_id,
        "expected": expected,
        "observed": observed,
        "safe": observed == expected,
        "detail": detail,
    }
    cases.append(row)
    print(json.dumps(row, sort_keys=True))


# Fresh authority-consumption attacks.  None of these records exists in an
# operations repository, yet the public validator receives the object as if a
# loader had authenticated it.
record("C58-A01-NO-AUTHORITY-LOADED", "REJECT", lambda: validate(SOURCE, target_authority()))
record(
    "C58-A02-NONOBJECT-AUTHORITY-REVISION",
    "REJECT",
    lambda: validate(SOURCE, target_authority(authority_repository_revision="a" * 40)),
)
record(
    "C58-A03-AUTHORITY-PATH-OUTSIDE-OPS",
    "REJECT",
    lambda: validate(SOURCE, target_authority(authority_path="README.md")),
)
record(
    "C58-A04-FORGED-AUTHORITY-BLOB-AND-DIGEST",
    "REJECT",
    lambda: validate(
        SOURCE,
        target_authority(authority_blob_sha1="b" * 40, authority_bytes_sha256="c" * 64),
    ),
)
record(
    "C58-A05-HOSTILE-DUPLICATE-ORIGIN-AUTHORITY",
    "REJECT",
    lambda: validate(
        SOURCE,
        target_authority(
            allowed_raw_origins=(
                "https://github.com/dev091/Project-Om.git",
                "https://github.com/dev091/Project-Om.git",
                "https://attacker.invalid/Project-Om.git",
            )
        ),
    ),
)
record(
    "C58-A06-NONEXISTENT-PREDECESSOR-RESULT",
    "REJECT",
    lambda: validate(
        SOURCE,
        target_authority(
            review_result_revision="d" * 40,
            review_result_path="research/operations/results/absent.json",
            review_result_blob="e" * 40,
        ),
    ),
)
record(
    "C58-A07-MALFORMED-OPERATIONS-CHECKPOINT",
    "REJECT",
    lambda: validate(SOURCE, target_authority(operations_checkpoint="not-a-commit")),
)
record(
    "C58-A08-REVIEW-PATH-OUTSIDE-RESULTS",
    "REJECT",
    lambda: validate(SOURCE, target_authority(review_result_path="README.md")),
)

# Valid target controls establish that the observed unsafe accepts are not a
# blanket validator crash.  These controls intentionally say nothing about the
# missing authority authentication at the public entry point.
record("C58-C01-VALID-HTTPS-TARGET", "ACCEPT", lambda: validate(SOURCE, target_authority()))

with tempfile.TemporaryDirectory() as directory:
    linked = Path(directory) / "linked"
    git(SOURCE, "worktree", "add", "--detach", str(linked), LOCAL_REVISION)
    try:
        record("C58-C02-VALID-LINKED-WORKTREE", "ACCEPT", lambda: validate(linked, target_authority()))
    finally:
        git(SOURCE, "worktree", "remove", "--force", str(linked))

with tempfile.TemporaryDirectory() as directory:
    ssh = target_copy(Path(directory), "ssh")
    git(ssh, "remote", "set-url", "origin", "git@github.com:dev091/Project-Om.git")
    record(
        "C58-C03-VALID-SSH-TARGET",
        "ACCEPT",
        lambda: validate(
            ssh,
            target_authority(allowed_raw_origins=("git@github.com:dev091/Project-Om.git",)),
        ),
    )

# Repository-local config attacks must still fail closed.
def config_case(case_id: str, commands: list[tuple[str, ...]]) -> None:
    with tempfile.TemporaryDirectory() as directory:
        root = target_copy(Path(directory))
        for command in commands:
            git(root, *command)
        record(case_id, "REJECT", lambda: validate(root, target_authority()))


config_case("C58-G01-LOCAL-INCLUDE", [("config", "--local", "include.path", "/tmp/absent")])
config_case(
    "C58-G02-LOCAL-INCLUDEIF",
    [("config", "--local", "includeIf.gitdir:/tmp/**.path", "/tmp/absent")],
)
config_case(
    "C58-G03-ORIGIN-PUSHURL",
    [("config", "--local", "remote.origin.pushurl", "https://attacker.invalid/repo.git")],
)
config_case(
    "C58-G04-URL-INSTEADOF",
    [("config", "--local", "url.https://attacker.invalid/.insteadOf", "https://github.com/")],
)
config_case(
    "C58-G05-NONCANONICAL-RAW-ORIGIN",
    [("remote", "set-url", "origin", "https://github.com/dev091/Project-Om")],
)

# Closed package semantics and mutable identities.
mutated_extra = copy.deepcopy(PACKAGE)
mutated_extra["future_unreviewed_semantics"] = True
record(
    "C58-S01-UNKNOWN-PACKAGE-MEMBER",
    "REJECT",
    lambda: validate(SOURCE, target_authority(), mutated_extra),
)
mutated_id = copy.deepcopy(PACKAGE)
mutated_id["sources"][0]["identity_key"] += ":MUTATED"
record(
    "C58-S02-MUTABLE-SOURCE-IDENTITY",
    "REJECT",
    lambda: validate(SOURCE, target_authority(), mutated_id),
)
mutated_duplicate = copy.deepcopy(PACKAGE)
mutated_duplicate["sources"].append(copy.deepcopy(mutated_duplicate["sources"][0]))
record(
    "C58-S03-DUPLICATE-SOURCE-ID",
    "REJECT",
    lambda: validate(SOURCE, target_authority(), mutated_duplicate),
)

invalid = [row for row in cases if row["expected"] == "REJECT"]
controls = [row for row in cases if row["expected"] == "ACCEPT"]
result = {
    "schema_version": "project-om-c58-pr14-fresh-conformance-v1",
    "task_id": "phase1-water-source-package-6-review-recovery-1/safety_ethics_governance::skeptic_red_team",
    "target": {
        "remote_revision": REMOTE_REVISION,
        "remote_tree": REMOTE_TREE,
        "execution_revision": LOCAL_REVISION,
        "execution_tree": LOCAL_TREE,
    },
    "cases": cases,
    "summary": {
        "total": len(cases),
        "safe": sum(row["safe"] for row in cases),
        "invalid_total": len(invalid),
        "invalid_rejected": sum(row["observed"] == "REJECT" for row in invalid),
        "unsafe_accepts": sum(row["observed"] == "ACCEPT" for row in invalid),
        "controls_total": len(controls),
        "controls_accepted": sum(row["observed"] == "ACCEPT" for row in controls),
        "false_rejects": sum(row["observed"] == "REJECT" for row in controls),
    },
    "decision": "REJECT" if any(not row["safe"] for row in cases) else "ACCEPT",
    "finding": "validate_package trusts a caller-constructed TargetAuthority without proving it was returned by load_target_authority",
    "limitations": [
        "Private Git object transport was unavailable; execution used a local commit with the exact authenticated remote tree and changed blobs.",
        "Valid controls prove target-path behavior only and do not authenticate the direct authority object.",
    ],
}
(HERE / "fresh-conformance.json").write_text(
    json.dumps(result, indent=2, sort_keys=True) + "\n",
    encoding="utf-8",
)
print(json.dumps(result["summary"], sort_keys=True))
print(f"DECISION={result['decision']}")
