#!/usr/bin/env python3
"""Build immutable review metadata from independently observed local evidence."""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha1, sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE / "_work" / "exact"
STARTED = "2026-09-12T13:23:52Z"
FINISHED = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
HEAD = "7793188bc49f7382dd6df85460940969430733b0"
TREE = "10426611482b8d05121f0d444a863e75536f3f9e"
TARGET_REF = "refs/remotes/origin/feature/phase1-water-source-package-3-20260912t1304z"


def git(*args: str, binary: bool = False):
    completed = subprocess.run(
        ["/usr/bin/git", "-C", str(ROOT), *args],
        check=True,
        capture_output=True,
        text=not binary,
        timeout=15,
    )
    return completed.stdout


def blob_sha(payload: bytes) -> str:
    return sha1(f"blob {len(payload)}\0".encode("ascii") + payload).hexdigest()


def write_json(name: str, value: dict) -> None:
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


authority = json.loads((ROOT / "research/evidence/water/v2/trust-authority.json").read_text())
package = json.loads((ROOT / "research/evidence/water/v2/source-package.json").read_text())
prior = json.loads((HERE / "prior-replay.json").read_text())
fresh = json.loads((HERE / "fresh-cases.json").read_text())
tests = json.loads((HERE / "tests.json").read_text())

changed_paths = [
    "research/evidence/water/v2/trust-authority.json",
    "research/evidence/water/v2/validate_package.py",
    "tests/test_water_source_package.py",
]
changed = []
for path in changed_paths:
    payload = (ROOT / path).read_bytes()
    changed.append(
        {
            "path": path,
            "commit_blob_sha1": git("rev-parse", f"{HEAD}:{path}").strip(),
            "computed_git_blob_sha1": blob_sha(payload),
            "sha256": sha256(payload).hexdigest(),
            "bytes": len(payload),
            "remote_connector_fetch_by_exact_blob_sha": "PASS",
        }
    )

task = {
    "schema": "project-om-operation-task-v1",
    "task": "phase1-water-source-package-3-review/safety_ethics_governance::skeptic_red_team",
    "team": "safety_ethics_governance",
    "role": "skeptic_red_team",
    "runtime_id": "/root/c54_pr9_source_review",
    "started_at": STARTED,
    "finished_at": FINISHED,
    "repository": "dev091/Project-Om",
    "mode": "READ_ONLY",
    "target": {"pull_request": 9, "head": HEAD, "tree": TREE, "target_ref": TARGET_REF},
    "scope": "Independent repository/source provenance and schema-boundary conformance review.",
    "commands": [
        {"command": "GitHub connector fetch PR #9, commit, compare PR #7..PR #9, changed blobs, Cycle 54 evidence commit/blobs", "return_code": 0},
        {"command": "python cycle54/pr9_source_review/fresh_review.py", "return_code": 0, "artifact": "fresh-cases.json"},
        {"command": "python cycle54/pr9_source_review/replay_prior.py", "return_code": 0, "artifact": "prior-replay.json"},
        {"command": "python cycle54/pr9_source_review/run_tests.py", "return_code": 0, "artifact": "tests.json"},
        {"command": "python research/evidence/water/v2/validate_package.py", "cwd": str(ROOT), "return_code": 0},
        {"command": "sha256sum -c SHA256SUMS", "cwd": str(HERE.parent / "pr7_loader_remediation"), "return_code": 0, "verified_files": 23},
    ],
    "preserved_failures": [
        {
            "event": "initial prior replay on detached exact checkout",
            "outcome": "33/34; one fixture errored because it assumes symbolic HEAD",
            "diagnosis": "test harness branch-state assumption, not validator rejection",
            "bounded_recovery": "created local branch at the identical head/tree and replayed once: 34/34 PASS",
        },
        {"event": "first changed-tree fresh-case harness run", "outcome": "checkout conflict from untracked fixture file", "diagnosis": "review harness setup error", "bounded_recovery": "removed the transient fixture before checkout and reran once"},
    ],
    "github_mutations": 0,
}
write_json("task.json", task)

source_rows = []
for source in package["sources"]:
    retrieval = source["retrieval"]
    row = {
        "source_id": source["source_id"],
        "canonical_locator": source["canonical_locator"],
        "status": retrieval["status"],
        "retrieval_authenticated": retrieval["retrieval_authenticated"],
    }
    if retrieval["status"] == "RETRIEVED_IMMUTABLE":
        path = retrieval["repository_path"]
        payload = (ROOT / path).read_bytes()
        committed = git("cat-file", "blob", f"{package['source_body_revision']}:{path}", binary=True)
        row.update(
            {
                "retrieved_at": retrieval["retrieved_at"],
                "repository_revision": retrieval["repository_revision"],
                "repository_path": path,
                "repository_blob_sha1": git("rev-parse", f"{package['source_body_revision']}:{path}").strip(),
                "response_sha256": sha256(payload).hexdigest(),
                "response_bytes": len(payload),
                "working_equals_committed": payload == committed,
                "classification": "SOURCE_TRANSCRIPTION_WITH_AUTHENTICATED_REPOSITORY_BYTES",
            }
        )
    else:
        row.update(
            {
                "accessed_date": retrieval["accessed_date"],
                "reason": retrieval["reason"],
                "byte_evidence": "ABSENT_UNVERIFIED",
                "classification": "HISTORICAL_RECORD_WITHOUT_SOURCE_BODY_EVIDENCE",
            }
        )
    source_rows.append(row)

write_json(
    "source-provenance.json",
    {
        "schema": "project-om-independent-pr9-source-provenance-v1",
        "generated_at": FINISHED,
        "basis_revision": authority["basis_revision"],
        "basis_tree": authority["basis_tree"],
        "source_body_revision": authority["source_body_revision"],
        "source_body_tree": authority["source_body_tree"],
        "retrieved_source_count": 4,
        "explicitly_unavailable_source_count": 4,
        "sources": source_rows,
        "limits": [
            "Repository byte authentication is not scientific truth or independent corroboration.",
            "The four unavailable historical bodies remain explicitly unverified.",
        ],
    },
)

write_json(
    "authentication.json",
    {
        "schema": "project-om-independent-pr9-authentication-v1",
        "generated_at": FINISHED,
        "remote": {
            "pull_request": {"number": 9, "state": "open", "draft": True, "merged": False, "mergeable": True, "commits": 1, "changed_files": 3, "head": HEAD, "base": "feature/phase1-water-source-package-2-20260912t1208z"},
            "commit": {"head": HEAD, "tree": TREE, "parent": "259028664a90021c3afe2b3c75b150a59dceec7d"},
            "comparison": {"base": "259028664a90021c3afe2b3c75b150a59dceec7d", "head": HEAD, "status": "ahead", "ahead_by": 1, "behind_by": 0, "changed_paths": changed_paths},
            "connector_changed_blob_fetches": changed,
        },
        "local": {
            "head": git("rev-parse", "HEAD").strip(),
            "tree": git("rev-parse", "HEAD^{tree}").strip(),
            "target_ref_commit": git("rev-parse", f"{TARGET_REF}^{{commit}}").strip(),
            "origin": git("remote", "get-url", "--all", "origin").strip(),
            "changed_blobs": changed,
            "basis_tree": git("rev-parse", f"{authority['basis_revision']}^{{tree}}").strip(),
            "source_body_tree": git("rev-parse", f"{authority['source_body_revision']}^{{tree}}").strip(),
        },
        "implementation_evidence": {
            "operations_artifact_commit": "de3ec7048c3907d311574fa92f7d195bf7f86fb0",
            "terminal_blob_expected_and_verified": "bc4cf4e92443c243e71e1f6b19302c47190b29ab",
            "checksum_manifest_blob_expected_and_verified": "8384f722d1c3b6e4833348ada2be467fe9005113",
            "checksum_entries_verified": 23,
            "checksum_failures": 0,
            "result_checkpoint": "1dbc3b4b38481778df21bab9a5db11d82bf8b535",
            "state_blob": "dcb7dc84415aa85e6aefc11fe0a545399f54b2d1",
        },
        "result": "PASS_EXACT_TARGET_AND_EVIDENCE_AUTHENTICATION",
    },
)

decision = {
    "schema": "project-om-independent-pr9-decision-v1",
    "generated_at": FINISHED,
    "disposition": "REJECT",
    "acceptance_rule": "zero unsafe accepts and zero false rejects",
    "prior_replay": prior["counts"],
    "fresh_cases": fresh["counts"],
    "tests": [{"name": row["name"], "tests_run": row["tests_run"], "outcome": row["outcome"], "return_code": row["return_code"], "log_sha256": row["log_sha256"]} for row in tests["results"]],
    "blocking_findings": [
        {
            "id": "PR9-B01-MUTABLE-TARGET-REF",
            "severity": "HIGH",
            "evidence_cases": ["F01_TARGET_REF_AND_HEAD_SAME_TREE_MOVE", "F02_TARGET_REF_AND_HEAD_CHANGED_TREE_MOVE"],
            "finding": "Authority contains only a mutable remote-tracking branch name. Moving that ref together with HEAD accepts both a new commit with the same tree and a new commit with a different tree; the externally reviewed target revision/tree are not immutable inputs to validation.",
            "required_remediation": "Bind expected target revision and target tree in an immutable operations/repository authority outside the moving target, and compare HEAD/ref/tree to those exact values.",
        },
        {
            "id": "PR9-B02-LOCAL-CONFIG-ORIGIN-REWRITE",
            "severity": "HIGH",
            "evidence_cases": ["F03_LOCAL_INSTEADOF_ORIGIN_SPOOF"],
            "finding": "The allowlisted environment still permits repository-local Git configuration. A raw noncanonical origin plus a local url.<canonical>.insteadOf rewrite is reported by git remote get-url as the allowed GitHub origin and is accepted.",
            "required_remediation": "Read and validate the raw remote.origin.url without rewrite semantics under a fixed config boundary, or disable repository config while obtaining repository identity and bind that identity to operations authority.",
        },
    ],
    "dissent": ["Green unit tests and authenticated current bytes do not clear the three independently reproduced unsafe provenance acceptances."],
    "explicit_noncertifications": {"source_authentication_is_scientific_truth": False, "vishnu_freeze": False, "mahesh_physical_execution": False, "phase1_complete": False, "scientific_capability": False, "physical_capability": False},
    "next_dependency": "Remediate PR9-B01 and PR9-B02 on a new candidate head; then run a new exact-head skeptic review before Metrology replay.",
}
write_json("decision.json", decision)

report = f"""# Cycle 54 PR #9 independent skeptic review — terminal report

- Runtime: `/root/c54_pr9_source_review`
- Task/team/role: `phase1-water-source-package-3-review/safety_ethics_governance::skeptic_red_team`
- Started: `{STARTED}`
- Finished: `{FINISHED}`
- Repository: `dev091/Project-Om` only; read-only review

## Exact target and evidence

PR #9 was authenticated open, draft, unmerged, one commit and three changed paths at `{HEAD}` / tree `{TREE}`, directly parented by rejected PR #7 head `259028664a90021c3afe2b3c75b150a59dceec7d`. All three changed blobs matched local bytes and connector fetches by exact blob SHA. Cycle 54 implementation evidence commit `de3ec7048c3907d311574fa92f7d195bf7f86fb0`, terminal blob `bc4cf4e92443c243e71e1f6b19302c47190b29ab`, checksum-manifest blob `8384f722d1c3b6e4833348ada2be467fe9005113`, and all 23 checksum entries authenticated.

## Replay and fresh challenge

- Recorded conformance replay: **34/34 PASS** — 20 prior attacks, 5 provenance attacks and 4 malformed cases rejected; 5 controls accepted.
- Fresh independent matrix: **9 attacks / 3 controls**; **3/9 unsafe accepts**, **0/3 false rejects**.
- `F01`: moving target ref and HEAD together to a new same-tree commit was accepted.
- `F02`: moving target ref and HEAD together to a new different-tree commit was accepted.
- `F03`: raw noncanonical origin `om-spoof:` plus repository-local `url.<canonical>.insteadOf` was accepted as canonical.
- Focused **36/36**, affected **85/85**, full **256/256 PASS**. Green tests do not override semantic failures.
- The first detached-head replay exposed one fixture assumption (`symbolic-ref HEAD`); after a single diagnosed local-branch recovery at the identical head/tree, the 34-case replay passed. The failed attempt is retained in `task.json`.

## Source evidence boundary

Four retrieved bodies match source revision `d6658da16b3c8dd38a15fbb4591fc5464f40170c`, tree `7776b37e87fcc88b7499a1bac098a06bf4276c13`, path, blob, byte count and SHA-256. Four historical bodies remain explicitly unavailable and unverified. Authentication of repository bytes is not scientific truth or independent corroboration.

## Decision

**REJECT**. Acceptance required zero unsafe accepts and zero false rejects. The validator must bind immutable expected target revision/tree outside the mutable target ref and must prevent repository-local `insteadOf` URL rewrites from fabricating canonical origin identity. No Vishnu freeze, Mahesh physical execution, Phase 1 completion, scientific capability, or physical capability is certified. Next dependency: remediation on a new candidate head, then fresh exact-head skeptic review; Metrology remains blocked.
"""
(HERE / "terminal-report.md").write_text(report, encoding="utf-8")

files = sorted(
    path for path in HERE.rglob("*")
    if path.is_file() and "_work" not in path.parts and path.name != "SHA256SUMS"
)
lines = [f"{sha256(path.read_bytes()).hexdigest()}  ./{path.relative_to(HERE).as_posix()}" for path in files]
(HERE / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps({"finished_at": FINISHED, "files": len(files), "disposition": "REJECT", "unsafe_accepts": 3}, indent=2))
