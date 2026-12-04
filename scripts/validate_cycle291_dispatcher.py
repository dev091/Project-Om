#!/usr/bin/env python3
"""Semantic fail-closed validator for the Cycle 291 exact-revision dispatcher."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

import yaml


WORKFLOW_PATH = ".github/workflows/cycle291-exact-revision-dispatch.yml"
EXPECTED_REPOSITORY = "dev091/Project-Om"
EXPECTED_JOB = "exact-revision-evidence"
EXPECTED_STEPS = (
    "Checkout reviewed dispatcher from main",
    "Authenticate default-branch dispatcher identity",
    "Initialize evidence and validate dispatcher contract",
    "Fetch immutable candidate and authenticated operations records",
    "Authenticate readiness index authority source bytes and reviewed workflow",
    "Checkout exact authenticated candidate and scrub credentials",
    "Set up Python",
    "Install candidate dependencies",
    "Compile and startup",
    "Focused trust and workbench gates",
    "Focused PNA evidence water and parallel gates",
    "Golden water byte comparison",
    "Full combined repository gate",
    "Finalize verdict clean proof and checksums",
    "Upload immutable exact-revision evidence",
)


def _as_mapping(value: Any, label: str, errors: list[str]) -> dict[str, Any]:
    if not isinstance(value, dict):
        errors.append(f"{label}-not-mapping")
        return {}
    return value


def _active_shell_lines(script: str) -> list[str]:
    """Return nonblank, non-comment shell lines outside quoted heredoc bodies."""
    lines: list[str] = []
    heredoc: str | None = None
    for raw in script.splitlines():
        stripped = raw.strip()
        if heredoc is not None:
            if stripped == heredoc:
                heredoc = None
            continue
        match = re.search(r"<<'([A-Za-z_][A-Za-z0-9_]*)'\s*$", stripped)
        if match:
            lines.append(stripped)
            heredoc = match.group(1)
            continue
        if stripped and not stripped.startswith("#"):
            lines.append(stripped)
    return lines


def _run_step(steps: list[dict[str, Any]], name: str, errors: list[str]) -> str:
    matches = [step for step in steps if step.get("name") == name]
    if len(matches) != 1:
        errors.append(f"step-count:{name}:{len(matches)}")
        return ""
    run = matches[0].get("run")
    if not isinstance(run, str):
        errors.append(f"step-run-missing:{name}")
        return ""
    active = _active_shell_lines(run)
    if not active or active[0] != "set -euo pipefail":
        errors.append(f"pipefail-missing:{name}")
    for line in active:
        if "|| true" in line or re.search(r"(?:^|[;&|])\s*true\s*(?:$|[;&|])", line):
            errors.append(f"masked-command:{name}")
            break
    return run


def _require_active(script: str, exact: str, code: str, errors: list[str]) -> None:
    if exact not in _active_shell_lines(script):
        errors.append(code)


def validate_text(text: str) -> list[str]:
    errors: list[str] = []
    try:
        document = yaml.load(text, Loader=yaml.BaseLoader)
    except yaml.YAMLError as exc:
        return [f"yaml-parse:{type(exc).__name__}"]
    root = _as_mapping(document, "root", errors)
    if set(root) != {"name", "on", "permissions", "concurrency", "jobs"}:
        errors.append("root-keys")

    events = _as_mapping(root.get("on"), "on", errors)
    if set(events) != {"workflow_dispatch"}:
        errors.append("event-not-workflow-dispatch-only")
    dispatch = _as_mapping(events.get("workflow_dispatch"), "workflow-dispatch", errors)
    if set(dispatch) != {"inputs"}:
        errors.append("dispatch-keys")
    inputs = _as_mapping(dispatch.get("inputs"), "inputs", errors)
    if set(inputs) != {"candidate_revision"}:
        errors.append("candidate-input-only")
    candidate = _as_mapping(inputs.get("candidate_revision"), "candidate-input", errors)
    if candidate.get("required") != "true" or candidate.get("type") != "string":
        errors.append("candidate-input-contract")

    if root.get("permissions") != {"contents": "read"}:
        errors.append("top-permissions-not-exact-read")
    concurrency = _as_mapping(root.get("concurrency"), "concurrency", errors)
    if concurrency != {
        "group": "cycle291-exact-revision-${{ inputs.candidate_revision }}",
        "cancel-in-progress": "false",
    }:
        errors.append("concurrency-not-exact-revision")

    jobs = _as_mapping(root.get("jobs"), "jobs", errors)
    if set(jobs) != {EXPECTED_JOB}:
        errors.append("single-job-required")
    job = _as_mapping(jobs.get(EXPECTED_JOB), "job", errors)
    if "permissions" in job:
        errors.append("job-permissions-forbidden")
    if job.get("timeout-minutes") != "20":
        errors.append("timeout-not-20")
    if job.get("runs-on") != "ubuntu-latest":
        errors.append("runner-not-pinned-contract")

    env = _as_mapping(job.get("env"), "job-env", errors)
    expected_env = {
        "CANDIDATE_REVISION": "${{ inputs.candidate_revision }}",
        "DISPATCH_REPOSITORY": "${{ github.repository }}",
        "DISPATCH_REF": "${{ github.ref }}",
        "DISPATCH_WORKFLOW_SHA": "${{ github.workflow_sha }}",
        "EVIDENCE": "${{ runner.temp }}/cycle291-evidence",
        "PYTHONPYCACHEPREFIX": "${{ runner.temp }}/cycle291-pycache-${{ inputs.candidate_revision }}",
    }
    if env != expected_env:
        errors.append("job-env-not-exact")

    raw_steps = job.get("steps")
    if not isinstance(raw_steps, list) or not all(isinstance(step, dict) for step in raw_steps):
        errors.append("steps-not-list")
        steps: list[dict[str, Any]] = []
    else:
        steps = raw_steps
    names = tuple(step.get("name") for step in steps)
    if names != EXPECTED_STEPS:
        errors.append("step-order-or-name")

    if steps:
        checkout = steps[0]
        if checkout.get("uses") != "actions/checkout@v4":
            errors.append("dispatcher-checkout-action")
        if checkout.get("with") != {
            "ref": "main",
            "fetch-depth": "1",
            "persist-credentials": "true",
        }:
            errors.append("dispatcher-checkout-not-explicit-main")

    identity = _run_step(steps, EXPECTED_STEPS[1], errors)
    for exact, code in (
        ('test "$DISPATCH_REPOSITORY" = "dev091/Project-Om"', "repository-identity-missing"),
        ('test "$DISPATCH_REF" = "refs/heads/main"', "main-ref-identity-missing"),
        ('test "$DISPATCH_WORKFLOW_SHA" = "$default_head"', "workflow-sha-head-equality-missing"),
        ('test "$remote_main" = "$default_head"', "remote-main-head-equality-missing"),
        ('git ls-remote --exit-code --heads origin refs/heads/main', "remote-main-proof-missing"),
        ('git fetch --no-tags origin refs/heads/om-research-operations:refs/remotes/origin/om-research-operations', "dispatcher-operations-fetch-missing"),
    ):
        _require_active(identity, exact, code, errors)
    if "python - <<'PY'" not in _active_shell_lines(identity):
        errors.append("dispatcher-authority-python-not-active")
    for token in (
        "dispatcher-authority/by-revision",
        "project_om_reviewed_dispatcher_authority",
        "dispatcher_revision",
        "dispatcher_tree_sha",
        ".github/workflows/cycle291-exact-revision-dispatch.yml",
        "git_blob_sha",
        "sha256",
        "size_bytes",
    ):
        if token not in identity:
            errors.append(f"dispatcher-authority-missing:{token}")

    initialize = _run_step(steps, EXPECTED_STEPS[2], errors)
    _require_active(
        initialize,
        '[[ "$CANDIDATE_REVISION" =~ ^[0-9a-f]{40}$ ]]',
        "lowercase-40-sha-validation-missing",
        errors,
    )
    _require_active(
        initialize,
        f"python scripts/validate_cycle291_dispatcher.py {WORKFLOW_PATH}",
        "semantic-self-validation-missing",
        errors,
    )

    fetch = _run_step(steps, EXPECTED_STEPS[3], errors)
    for exact, code in (
        ('git ls-remote --exit-code --heads origin | awk -v sha="$CANDIDATE_REVISION" \'$1 == sha { found=1 } END { exit !found }\'', "candidate-branch-head-proof-missing"),
        ('git fetch --no-tags --depth=1 origin "$CANDIDATE_REVISION"', "exact-candidate-fetch-missing"),
        ('test "$resolved_head" = "$CANDIDATE_REVISION"', "candidate-fetch-head-equality-missing"),
    ):
        _require_active(fetch, exact, code, errors)
    authority = _run_step(steps, EXPECTED_STEPS[4], errors)
    active_authority = _active_shell_lines(authority)
    if "python - <<'PY'" not in active_authority:
        errors.append("authority-python-not-active")
    for token in (
        "readiness/by-revision",
        "authority-index",
        "source_authority_record",
        "records_revision",
        "merge-base",
        "required_files",
        "execution_workflow",
        "git_blob_sha",
        "sha256",
        "size_bytes",
    ):
        if token not in authority:
            errors.append(f"authority-semantic-missing:{token}")

    candidate_checkout = _run_step(steps, EXPECTED_STEPS[5], errors)
    for exact, code in (
        ('git checkout --detach "$CANDIDATE_REVISION"', "detached-candidate-checkout-missing"),
        ('test "$resolved_head" = "$CANDIDATE_REVISION"', "candidate-checkout-head-equality-missing"),
        ('test "$resolved_tree" = "$authenticated_tree"', "candidate-tree-equality-missing"),
        ("git config --local --unset-all http.https://github.com/.extraheader", "credential-scrub-missing"),
    ):
        _require_active(candidate_checkout, exact, code, errors)

    for step in steps:
        run = step.get("run")
        if isinstance(run, str) and "${{ inputs.candidate_revision }}" in run:
            errors.append(f"unsafe-input-in-shell:{step.get('name')}")

    gate_scripts = "\n".join(
        step.get("run", "") for step in steps if isinstance(step.get("run"), str)
    )
    for token in (
        "tests.test_repository_trust",
        "tests.test_protected_evaluation",
        "tests.test_pna_contract",
        "tests.test_parallel_executor",
        "python -m unittest discover -s tests -p 'test_*.py' -v",
        "cmp --silent",
    ):
        if token not in gate_scripts:
            errors.append(f"reviewed-gate-missing:{token}")

    final = _run_step(steps, EXPECTED_STEPS[13], errors)
    final_active = _active_shell_lines(final)
    required_final = (
        'git status --porcelain=v1 --untracked-files=all | tee "$EVIDENCE/post-status.txt"',
        'printf \'%s\\n\' "$verdict" > "$EVIDENCE/final-verdict.txt"',
        '(cd "$EVIDENCE" && find . -type f ! -name checksums.sha256 -print0 | sort -z | xargs -0 sha256sum > checksums.sha256)',
        '(cd "$EVIDENCE" && sha256sum -c checksums.sha256)',
        'test "$verdict" = "PASS"',
    )
    for exact in required_final:
        if exact not in final_active:
            errors.append(f"finalization-missing:{exact[:30]}")
    positions = [final.find(exact) for exact in required_final]
    if any(position < 0 for position in positions) or positions != sorted(positions):
        errors.append("verdict-checksum-clean-order")

    upload_matches = [step for step in steps if step.get("name") == EXPECTED_STEPS[14]]
    if len(upload_matches) == 1:
        upload = upload_matches[0]
        if upload.get("if") != "${{ always() }}" or upload.get("uses") != "actions/upload-artifact@v4":
            errors.append("artifact-not-always-uploaded")
        expected_with = {
            "name": "cycle291-exact-revision-evidence-${{ inputs.candidate_revision }}",
            "path": "${{ runner.temp }}/cycle291-evidence",
            "if-no-files-found": "error",
            "retention-days": "90",
        }
        if upload.get("with") != expected_with:
            errors.append("artifact-controls-not-exact")

    return sorted(set(errors))


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: {argv[0]} WORKFLOW", file=sys.stderr)
        return 2
    errors = validate_text(Path(argv[1]).read_text(encoding="utf-8"))
    if errors:
        print("dispatcher validation failed: " + ", ".join(errors), file=sys.stderr)
        return 1
    print("cycle291 semantic exact-revision dispatcher contract PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
