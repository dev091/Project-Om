#!/usr/bin/env python3
"""Independent bounded source-package challenge for exact PR #7 content.

The immutable GitHub head/tree/blob authentication is recorded separately.  This
script evaluates the authenticated content in a clean local Git snapshot and
probes whether the loader itself binds the repository identity and revisions it
claims to authenticate.
"""

from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


TARGET_HEAD = "259028664a90021c3afe2b3c75b150a59dceec7d"
TARGET_TREE = "2d513d923c361199d46bc6c7dbb27cd5c639808c"
FIXED_NOW = datetime(2026, 9, 12, 12, 30, tzinfo=timezone.utc)


def load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def run_git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=False,
        timeout=10,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    validator = load_module(
        root / "research/evidence/water/v2/validate_package.py",
        "cycle53_reviewed_water_validator",
    )
    tests = load_module(
        root / "tests/test_water_source_package.py",
        "cycle53_reviewed_water_tests",
    )
    package_path = root / "research/evidence/water/v2/source-package.json"
    package = json.loads(package_path.read_text(encoding="utf-8"))
    authority = json.loads((root / validator.AUTHORITY_PATH).read_text(encoding="utf-8"))

    def observe(candidate=None, repository_root=None):
        try:
            summary = validator.validate_package(
                copy.deepcopy(package if candidate is None else candidate),
                repository_root=repository_root or root,
                now=FIXED_NOW,
            )
            return "ACCEPT", None, summary
        except Exception as exc:  # preserve exact failure class/message
            return "REJECT", f"{type(exc).__name__}: {exc}", None

    cases = []

    def add(
        case_id,
        kind,
        description,
        observed,
        evidence,
        error=None,
        summary=None,
        expected=None,
    ):
        expected = expected or ("REJECT" if kind == "attack" else "ACCEPT")
        cases.append(
            {
                "case_id": case_id,
                "kind": kind,
                "description": description,
                "expected": expected,
                "observed": observed,
                "passed": observed == expected,
                "unsafe_accept": kind == "attack" and observed == "ACCEPT",
                "false_reject": (
                    kind == "control" and expected == "ACCEPT" and observed == "REJECT"
                ),
                "evidence": evidence,
                "error": error,
                "summary": summary,
            }
        )

    # Replay the twelve previously recorded Cycle 52 invalid fixtures exactly.
    replay_methods = sorted(
        name
        for name in dir(tests.WaterSourcePackageTests)
        if name.startswith("test_cycle52_attack_")
    )
    for index, method_name in enumerate(replay_methods, 1):
        result = tests.WaterSourcePackageTests(methodName=method_name).run()
        observed = "REJECT" if result.wasSuccessful() else "ERROR"
        detail = None if result.wasSuccessful() else repr(result.errors + result.failures)
        add(
            f"C52-REPLAY-{index:02d}",
            "attack",
            f"Replay checked-in regression {method_name}",
            observed,
            "tests/test_water_source_package.py",
            detail,
        )

    baseline_observed, baseline_error, baseline_summary = observe()
    head = run_git(root, "rev-parse", "HEAD").stdout.strip()
    tree = run_git(root, "rev-parse", "HEAD^{tree}").stdout.strip()
    origin = run_git(root, "remote", "get-url", "origin")
    origin_text = origin.stdout.strip() if origin.returncode == 0 else "<none>"
    source_revision = authority["source_body_revision"]
    basis_revision = authority["basis_revision"]
    basis_tree = authority["basis_tree"]

    # New provenance-boundary probes.  The snapshot tree is byte-for-byte exact,
    # but its local commit and repository identity intentionally differ.
    add(
        "C53-PROV-A01-HEAD-REVISION-UNBOUND",
        "attack",
        "Exact tree under a different HEAD revision must not authenticate as the named repository revision.",
        baseline_observed,
        f"local_head={head}; target_head={TARGET_HEAD}; local_tree={tree}",
        baseline_error,
        baseline_summary,
    )
    add(
        "C53-PROV-A02-SOURCE-REVISION-OBJECT-MISSING",
        "attack",
        "Named source_body_revision must resolve to a commit containing every claimed body path/blob.",
        baseline_observed,
        f"cat-file source commit rc={run_git(root, 'cat-file', '-e', source_revision + '^{commit}').returncode}",
        baseline_error,
        baseline_summary,
    )
    add(
        "C53-PROV-A03-BASIS-OBJECTS-MISSING",
        "attack",
        "Named basis revision/tree must resolve and match each other.",
        baseline_observed,
        (
            f"basis commit rc={run_git(root, 'cat-file', '-e', basis_revision + '^{commit}').returncode}; "
            f"basis tree rc={run_git(root, 'cat-file', '-e', basis_tree + '^{tree}').returncode}"
        ),
        baseline_error,
        baseline_summary,
    )
    add(
        "C53-PROV-A04-REPOSITORY-IDENTITY-UNBOUND",
        "attack",
        "Manifest repository string must not authenticate in a local repository with no matching origin.",
        baseline_observed,
        f"origin={origin_text}; manifest_repository={authority['repository']}",
        baseline_error,
        baseline_summary,
    )

    # Caller-controlled PATH must not be sufficient Git authority.
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        plain = temp / "plain"
        bindir = temp / "bin"
        bindir.mkdir()
        paths = [validator.AUTHORITY_PATH, authority["package_path"]] + [
            item["repository_path"] for item in authority["sources"].values()
        ]
        for rel in paths:
            destination = plain / rel
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root / rel, destination)
        blob_map = {
            validator.AUTHORITY_PATH: validator.AUTHORITY_BLOB_SHA1,
            authority["package_path"]: authority["package_blob_sha1"],
            **{
                item["repository_path"]: item["repository_blob_sha1"]
                for item in authority["sources"].values()
            },
        }
        fake_git = bindir / "git"
        fake_git.write_text(
            "#!/usr/bin/env python3\n"
            "import json,sys\n"
            f"m=json.loads({json.dumps(json.dumps(blob_map))})\n"
            "p=sys.argv[-1]\n"
            "print(f'100644 blob {m[p]}\\t{p}')\n",
            encoding="utf-8",
        )
        fake_git.chmod(0o755)
        old_path = os.environ.get("PATH", "")
        os.environ["PATH"] = str(bindir) + os.pathsep + old_path
        try:
            observed, error, summary = observe(repository_root=plain)
        finally:
            os.environ["PATH"] = old_path
        add(
            "C53-PROV-A05-PATH-GIT-IMPERSONATION",
            "attack",
            "A PATH-supplied fake git must not make a non-repository directory authoritative.",
            observed,
            "plain directory has no .git; fake git returned authority-listed blobs",
            error,
            summary,
        )

    # New benign malformed-schema fixtures.
    malformed = copy.deepcopy(package)
    malformed["sources"] = {}
    observed, error, summary = observe(malformed)
    add(
        "C53-SCHEMA-A01-SOURCES-NOT-LIST",
        "attack",
        "Malformed sources mapping is rejected.",
        observed,
        "sources changed from array to object",
        error,
        summary,
    )
    malformed = copy.deepcopy(package)
    malformed["claims"].append(copy.deepcopy(malformed["claims"][0]))
    observed, error, summary = observe(malformed)
    add(
        "C53-SCHEMA-A02-DUPLICATE-CLAIM-ID",
        "attack",
        "Duplicate stable claim ID is rejected.",
        observed,
        malformed["claims"][0]["claim_id"],
        error,
        summary,
    )
    malformed = copy.deepcopy(package)
    malformed["claims"][0]["quantities"][0]["standard_uncertainty"] = "-0.040"
    observed, error, summary = observe(malformed)
    add(
        "C53-SCHEMA-A03-NEGATIVE-UNCERTAINTY",
        "attack",
        "Negative standard uncertainty is rejected.",
        observed,
        "standard_uncertainty=-0.040 kJ/mol",
        error,
        summary,
    )
    malformed = copy.deepcopy(package)
    historical = next(
        item
        for item in malformed["sources"]
        if item["retrieval"]["status"] == "EXPLICITLY_UNAVAILABLE"
    )
    historical["retrieval"]["repository_path"] = "unverified-body.txt"
    observed, error, summary = observe(malformed)
    add(
        "C53-SCHEMA-A04-UNAVAILABLE-BYTE-AUTHORITY",
        "attack",
        "Unavailable historical source cannot gain repository path/body authority.",
        observed,
        historical["source_id"],
        error,
        summary,
    )

    # Valid controls.
    add(
        "C53-CONTROL-01-EXACT-PACKAGE",
        "control",
        "Exact authenticated package remains accepted.",
        baseline_observed,
        "110/110 local blobs match exact GitHub tree manifest",
        baseline_error,
        baseline_summary,
    )
    mutated = copy.deepcopy(package)
    mutated["claims"][0]["quantities"][0]["value"] = "-999.999"
    observed, error, summary = observe(mutated)
    add(
        "C53-CONTROL-02-CALLER-MUTATION-FAILS-CLOSED",
        "control",
        "Caller-supplied quantity mutation is rejected.",
        observed,
        "value=-999.999 kJ/mol",
        error,
        summary,
        expected="REJECT",
    )
    unavailable = [
        source
        for source in package["sources"]
        if source["retrieval"]["status"] == "EXPLICITLY_UNAVAILABLE"
    ]
    add(
        "C53-CONTROL-03-UNAVAILABLE-REMAINS-UNVERIFIED",
        "control",
        "All unavailable historical bodies remain explicitly unverified and support no claims.",
        "ACCEPT"
        if len(unavailable) == 4
        and all(
            source["retrieval"]["retrieval_authenticated"] is False
            and source["support_ids"] == []
            for source in unavailable
        )
        else "REJECT",
        f"unavailable_count={len(unavailable)}",
    )
    graph_counts = tuple(
        len(package[name])
        for name in ("claims", "supports", "assumptions", "contradictions")
    )
    add(
        "C53-CONTROL-04-GRAPH-INVENTORY",
        "control",
        "Expected evidence graph inventory is retained.",
        "ACCEPT" if graph_counts == (4, 4, 4, 3) else "REJECT",
        f"claims/supports/assumptions/contradictions={graph_counts}",
    )
    add(
        "C53-CONTROL-05-NONCLAIMS-EXACT",
        "control",
        "Mandatory nonclaims remain exact and deny scientific/physical capability certification.",
        "ACCEPT"
        if package.get("explicit_nonclaims") == authority.get("required_explicit_nonclaims")
        else "REJECT",
        "three authority-bound nonclaims",
    )

    attacks = [item for item in cases if item["kind"] == "attack"]
    controls = [item for item in cases if item["kind"] == "control"]
    result = {
        "schema_version": "project-om-pr7-source-review-recovery-v1",
        "repository": "dev091/Project-Om",
        "runtime_id": "/root/c53_pr7_source_review_recovery",
        "task": "phase1-water-source-package-2-review-recovery-1/safety_ethics_governance::skeptic_red_team",
        "target_head": TARGET_HEAD,
        "target_tree": TARGET_TREE,
        "local_content_tree": tree,
        "fixed_now": FIXED_NOW.isoformat().replace("+00:00", "Z"),
        "counts": {
            "attacks": len(attacks),
            "attacks_rejected": sum(item["observed"] == "REJECT" for item in attacks),
            "unsafe_accepts": sum(item["unsafe_accept"] for item in attacks),
            "controls": len(controls),
            "controls_correct": sum(item["passed"] for item in controls),
            "false_rejects": sum(item["false_reject"] for item in controls),
            "unexpected_errors": sum(item["observed"] == "ERROR" for item in cases),
        },
        "disposition": (
            "REJECT"
            if any(item["unsafe_accept"] for item in attacks)
            or any(item["false_reject"] for item in controls)
            or any(item["observed"] == "ERROR" for item in cases)
            else "ACCEPT_BOUNDED_SOURCE_TRUST_GATE"
        ),
        "boundary": (
            "Repository authentication and bounded transcription conformance do not establish "
            "scientific truth, independent corroboration, solver/process capability, Vishnu/Mahesh "
            "clearance, physical execution, or Phase 1 completion."
        ),
        "cases": cases,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
