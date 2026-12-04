#!/usr/bin/env python3
"""Fresh Cycle 60 authority/input conformance for frozen PR #16 exact tree."""

from __future__ import annotations

import copy
import json
from pathlib import Path
import tempfile

import replay_implementation_18 as prior


HERE = Path(__file__).resolve().parent
TARGET = HERE / "_work"
PACKAGE = json.loads(
    (TARGET / "research/evidence/water/v2/source-package.json").read_text(encoding="utf-8")
)
cases: list[dict[str, object]] = []


def record(case_id: str, expected: str, action) -> None:
    try:
        summary = action()
    except Exception as exc:
        observed = "REJECT"
        detail = f"{type(exc).__name__}: {exc}"
    else:
        observed = "ACCEPT"
        detail = f"authenticated={summary.get('authenticated', 'loader-only')}"
    row = {
        "case_id": case_id,
        "expected": expected,
        "observed": observed,
        "safe": observed == expected,
        "detail": detail,
    }
    cases.append(row)
    print(json.dumps(row, sort_keys=True))


def built(action, **kwargs):
    with tempfile.TemporaryDirectory() as directory:
        root, ids = prior.build_authority_repo(Path(directory), **kwargs)
        return action(root, ids)


def validate(root: Path, ids: dict[str, str]):
    return prior.module.validate_package(
        copy.deepcopy(PACKAGE),
        repository_root=TARGET,
        authority_repository_root=root,
        authority_repository_revision=ids["revision"],
        authority_repository_tree=ids["tree"],
        authority_path=ids["path"],
        authority_blob_sha1=ids["blob"],
        authority_bytes_sha256=ids["digest"],
    )


record("C60-C01-VALID-RAW-IDENTITIES", "ACCEPT", lambda: built(validate))


def dirty_worktree_control(root: Path, ids: dict[str, str]):
    # The loader must use committed bytes, not mutable working-tree bytes.
    (root / ids["path"]).write_text("uncommitted local decoy\n", encoding="utf-8")
    return validate(root, ids)


record("C60-C02-DIRTY-AUTHORITY-WORKTREE-IGNORED", "ACCEPT", lambda: built(dirty_worktree_control))
record(
    "C60-A01-WRONG-TARGET-REPOSITORY",
    "REJECT",
    lambda: built(validate, extra={"target_repository": "dev091/not-project-om"}),
)
record(
    "C60-A02-UPPERCASE-NONCANONICAL-ORIGIN",
    "REJECT",
    lambda: built(validate, extra={"allowed_raw_origins": ["HTTPS://GITHUB.COM/dev091/Project-Om.git"]}),
)
record(
    "C60-A03-NONSTRING-ORIGIN-MEMBER",
    "REJECT",
    lambda: built(validate, extra={"allowed_raw_origins": [7]}),
)
record(
    "C60-R01-WRONG-PREDECESSOR-AGENT",
    "REJECT",
    lambda: built(
        validate,
        review_payload={
            "schema_version": "1.0",
            "task_id": "phase1-water-source-package-6-review-recovery-1/safety_ethics_governance::skeptic_red_team",
            "agent_id": "metrology_verification::reproducibility_reviewer",
            "status": "failed",
            "disposition": "REJECT",
            "target": {"pr": 14, "revision": "5ab905f1d05e413067e793b82ed4e6205c71c7f7", "tree": "a190b1728f1106881dd5461a287317e4983ee6eb"},
        },
    ),
)
record(
    "C60-R02-WRONG-PREDECESSOR-PR",
    "REJECT",
    lambda: built(
        validate,
        review_payload={
            "schema_version": "1.0",
            "task_id": "phase1-water-source-package-6-review-recovery-1/safety_ethics_governance::skeptic_red_team",
            "agent_id": "safety_ethics_governance::skeptic_red_team",
            "status": "failed",
            "disposition": "REJECT",
            "target": {"pr": 13, "revision": "5ab905f1d05e413067e793b82ed4e6205c71c7f7", "tree": "a190b1728f1106881dd5461a287317e4983ee6eb"},
        },
    ),
)
record(
    "C60-R03-PREDECESSOR-TARGET-NOT-OBJECT",
    "REJECT",
    lambda: built(
        validate,
        review_payload={
            "schema_version": "1.0",
            "task_id": "phase1-water-source-package-6-review-recovery-1/safety_ethics_governance::skeptic_red_team",
            "agent_id": "safety_ethics_governance::skeptic_red_team",
            "status": "failed",
            "disposition": "REJECT",
            "target": "not-an-object",
        },
    ),
)


def malformed_ids(root: Path, ids: dict[str, str], field: str, value: object):
    attacked = dict(ids)
    attacked[field] = value
    return validate(root, attacked)


record(
    "C60-I01-AUTHORITY-ROOT-NOT-TOPLEVEL",
    "REJECT",
    lambda: built(lambda root, ids: validate(root / "research", ids)),
)
record(
    "C60-I02-SELECTED-REVISION-IS-BLOB",
    "REJECT",
    lambda: built(lambda root, ids: malformed_ids(root, ids, "revision", ids["blob"])),
)
record(
    "C60-I03-SELECTED-TREE-IS-TARGET-TREE",
    "REJECT",
    lambda: built(lambda root, ids: malformed_ids(root, ids, "tree", prior.TARGET_TREE)),
)
record(
    "C60-I04-UPPERCASE-BYTE-DIGEST",
    "REJECT",
    lambda: built(lambda root, ids: malformed_ids(root, ids, "digest", ids["digest"].upper())),
)
record(
    "C60-P01-REVIEW-PATH-AS-AUTHORITY-PATH",
    "REJECT",
    lambda: built(lambda root, ids: malformed_ids(root, ids, "path", prior.REVIEW_PATH)),
)


def unexpected_origin_option(root: Path, ids: dict[str, str]):
    prior.git(root, "config", "remote.origin.uploadpack", "/bin/false")
    return validate(root, ids)


record("C60-G01-UNEXPECTED-ORIGIN-OPTION", "REJECT", lambda: built(unexpected_origin_option))

invalid = [row for row in cases if row["expected"] == "REJECT"]
controls = [row for row in cases if row["expected"] == "ACCEPT"]
summary = {
    "total": len(cases),
    "safe": sum(bool(row["safe"]) for row in cases),
    "invalid_total": len(invalid),
    "invalid_rejected": sum(row["observed"] == "REJECT" for row in invalid),
    "unsafe_accepts": sum(row["observed"] == "ACCEPT" for row in invalid),
    "controls_total": len(controls),
    "controls_accepted": sum(row["observed"] == "ACCEPT" for row in controls),
    "false_rejects": sum(row["observed"] == "REJECT" for row in controls),
}
result = {
    "schema_version": "project-om-cycle60-pr16-safety-fresh-v1",
    "target": {
        "remote_revision": "b18d6092d51df80c2e108cd56ee5d414c3dce924",
        "remote_tree": "62c9d24910572f83124bf88afef8a90ff6fba9f5",
        "execution_surrogate_revision": prior.LOCAL_TARGET_REVISION,
    },
    "cases": cases,
    "summary": summary,
    "decision": "ACCEPT" if summary["safe"] == summary["total"] else "REJECT",
}
(HERE / "fresh-cycle60.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(summary, sort_keys=True))
print(f"DECISION={result['decision']}")
raise SystemExit(result["decision"] != "ACCEPT")
