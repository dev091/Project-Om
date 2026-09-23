from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml


WORKFLOW = ".github/workflows/cycle293-exact-revision-dispatch.yml"
RUNNER_SCOPED_ENV = {
    "TRUSTED_ROOT": "${{ runner.temp }}/cycle293-trusted",
    "EVIDENCE": "${{ runner.temp }}/cycle293-evidence",
    "PYTHONPYCACHEPREFIX": "${{ runner.temp }}/cycle293-pycache-${{ inputs.candidate_revision }}",
}
AUTHORITY = "scripts/cycle293_authority.py"
FINALIZER = "scripts/cycle293_finalize.py"
VALIDATOR = "scripts/validate_cycle293_dispatcher.py"
ENVIRONMENT_LOCK = "validation/cycle296-environment-lock.json"
REQUIREMENTS_LOCK = "requirements-cycle296.lock"
AUTHORITY_SHA256 = "748c594b3ad3b0c74427d3a857164bdadc870e1a3ac8cc76e939f26713f500bb"
FINALIZER_SHA256 = "02cd6840147ae581413adf49a01f2cb4730e5f7b622b86aee8d00b353d479277"
AUTHORITY_BYTES = 24739
FINALIZER_BYTES = 40635
CHECKOUT_ACTION = "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683"
SETUP_PYTHON_ACTION = "actions/setup-python@42375524e23c412d93fb67b49958b491fce71c38"
UPLOAD_ACTION = "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"
DOWNLOAD_ACTION = "actions/download-artifact@d3f86a106a0bac45b974a628896c90dbdf5c8093"
ISOLATED_VERIFIER = "scripts/cycle300_receipt_verifier.py"
ISOLATED_VERIFIER_SHA256 = "ee14075225418fcb1be50b97bef7fe0392b2793187d88f96ede856b1dcbef7ff"
ISOLATED_VERIFIER_BYTES = 10155


# Every sha256 literal the workflow pins, keyed by the path token it is paired
# with in the workflow text. Both the repository path and the staged copy are
# checked, so a pin cannot drift from the file it claims to identify.
PINNED_BY_TOKEN = {
    AUTHORITY: AUTHORITY,
    '"$TRUSTED_ROOT/authority.py"': AUTHORITY,
    FINALIZER: FINALIZER,
    '"$TRUSTED_ROOT/finalize.py"': FINALIZER,
    ISOLATED_VERIFIER: ISOLATED_VERIFIER,
    '"$TRUSTED_ROOT/receipt_verifier.py"': ISOLATED_VERIFIER,
    VALIDATOR: VALIDATOR,
    '"$TRUSTED_ROOT/validator.py"': VALIDATOR,
}

PIN_PATTERN = re.compile(r"'([0-9a-f]{64})'\s+(\S+)")


def validate_workflow_pins(text: str, root: Path, errors: list[str]) -> None:
    """Fail when a digest the workflow pins no longer matches the file it names.

    The validator is itself pinned by the workflow it validates, so without this
    it reports PASS on a workflow whose own trust anchor has gone stale -- which
    is exactly how a stale validator pin reached main once before. Checking the
    literals against the files closes the defect class, not one instance.
    """
    seen: set[str] = set()
    for digest, token in PIN_PATTERN.findall(text):
        relative = PINNED_BY_TOKEN.get(token)
        if relative is None:
            errors.append("pin-unknown-target")
            continue
        seen.add(token)
        try:
            data = (root / relative).read_bytes()
        except OSError:
            errors.append(f"pin-target-unreadable:{relative}")
            continue
        if hashlib.sha256(data).hexdigest() != digest:
            errors.append(f"pin-stale:{relative}")
    missing = sorted(set(PINNED_BY_TOKEN) - seen)
    if missing:
        errors.append("pin-missing")
TRUSTED_PYTHON = "/opt/hostedtoolcache/Python/3.12.14/x64/bin/python"
TRUSTED_FIELDS = {
    "DISPATCH_REPOSITORY", "DISPATCH_REF", "DISPATCH_WORKFLOW_SHA", "CHECKOUT_HEAD",
    "CHECKOUT_TREE", "REMOTE_MAIN", "AUTHORITY_SHA256", "FINALIZER_SHA256",
    "AUTHORITY_BYTES", "FINALIZER_BYTES", "TRUSTED_ROOT", "EVIDENCE",
}


def mapping(value: Any, code: str, errors: list[str]) -> dict[str, Any]:
    if type(value) is not dict:
        errors.append(code)
        return {}
    return value


def active_lines(run: str) -> list[str]:
    return [line.strip() for line in run.splitlines() if line.strip() and not line.lstrip().startswith("#")]


def _function_names(tree: ast.AST) -> set[str]:
    return {node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def validate_modules(root: Path, errors: list[str]) -> None:
    identities = {
        AUTHORITY: (AUTHORITY_SHA256, AUTHORITY_BYTES),
        FINALIZER: (FINALIZER_SHA256, FINALIZER_BYTES),
    }
    for relative, (digest, size) in identities.items():
        try:
            data = (root / relative).read_bytes()
            tree = ast.parse(data.decode("utf-8"))
        except (OSError, UnicodeDecodeError, SyntaxError):
            errors.append(f"module-invalid:{relative}")
            continue
        if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
            errors.append(f"module-identity:{relative}")
        names = _function_names(tree)
        expected = (
            {"verify_dispatcher", "stage_trusted", "verify_stage", "verify_candidate", "assert_credentials_scrubbed"}
            if relative == AUTHORITY else {"atomic_write", "ledger", "verify", "finalize", "expected_command", "_authenticate_repository"}
        )
        if not expected.issubset(names):
            errors.append(f"module-functions:{relative}")
    try:
        verifier_bytes = (root / ISOLATED_VERIFIER).read_bytes()
        verifier_tree = ast.parse(verifier_bytes.decode("utf-8"))
        if (len(verifier_bytes) != ISOLATED_VERIFIER_BYTES
                or hashlib.sha256(verifier_bytes).hexdigest() != ISOLATED_VERIFIER_SHA256
                or not {"verify", "_runtime_identity", "_trusted_finalizer_verify"}.issubset(
                    _function_names(verifier_tree)
                )):
            errors.append("isolated-verifier-identity")
    except (OSError, UnicodeDecodeError, SyntaxError):
        errors.append("isolated-verifier-invalid")
    try:
        validator_tree = ast.parse((root / VALIDATOR).read_text(encoding="utf-8"))
    except (OSError, SyntaxError):
        errors.append("validator-ast-invalid")
    else:
        if not {"validate_modules", "validate_text"}.issubset(_function_names(validator_tree)):
            errors.append("validator-functions")
    try:
        environment = json.loads((root / ENVIRONMENT_LOCK).read_text(encoding="utf-8"))
        requirements = (root / REQUIREMENTS_LOCK).read_bytes()
    except (OSError, json.JSONDecodeError):
        errors.append("environment-lock-invalid")
    else:
        requirement = environment.get("requirements_lock") if type(environment) is dict else None
        expected_actions = {
            "actions/checkout": CHECKOUT_ACTION.split("@", 1)[1],
            "actions/setup-python": SETUP_PYTHON_ACTION.split("@", 1)[1],
            "actions/upload-artifact": UPLOAD_ACTION.split("@", 1)[1],
        }
        runner = environment.get("runner") if type(environment) is dict else None
        artifacts = environment.get("artifacts") if type(environment) is dict else None
        if (
            type(requirement) is not dict
            or requirement.get("path") != REQUIREMENTS_LOCK
            or requirement.get("size_bytes") != len(requirements)
            or requirement.get("sha256") != hashlib.sha256(requirements).hexdigest()
            or requirement.get("installer_flags") != ["--require-hashes", "--only-binary=:all:"]
            or type(runner) is not dict
            or runner.get("label") != "ubuntu-24.04"
            or environment.get("python_version") != "3.12.14"
            or environment.get("actions") != expected_actions
            or type(artifacts) is not dict
            or len(artifacts) != 22
            or requirements.decode("utf-8").count("--hash=sha256:") != len(artifacts)
        ):
            errors.append("environment-lock-identity")


def validate_text(text: str, root: Path = Path(".")) -> list[str]:
    errors: list[str] = []
    try:
        doc = yaml.load(text, Loader=yaml.BaseLoader)
    except yaml.YAMLError:
        return ["yaml-parse"]
    top = mapping(doc, "root-not-map", errors)
    if set(top) != {"name", "on", "permissions", "concurrency", "jobs"}:
        errors.append("root-keys")
    if top.get("permissions") != {"contents": "read"}:
        errors.append("permissions")
    events = mapping(top.get("on"), "events", errors)
    if set(events) != {"workflow_dispatch"}:
        errors.append("events-only-dispatch")
    dispatch = mapping(events.get("workflow_dispatch"), "dispatch", errors)
    inputs = mapping(dispatch.get("inputs"), "inputs", errors)
    if set(inputs) != {"candidate_revision"}:
        errors.append("candidate-only")
    candidate = mapping(inputs.get("candidate_revision"), "candidate", errors)
    if candidate.get("required") != "true" or candidate.get("type") != "string":
        errors.append("candidate-schema")
    if top.get("concurrency") != {
        "group": "cycle293-exact-revision-${{ inputs.candidate_revision }}",
        "cancel-in-progress": "false",
    }:
        errors.append("concurrency")
    jobs = mapping(top.get("jobs"), "jobs", errors)
    if set(jobs) != {"remote-snapshot", "exact-revision-evidence", "verify-isolated-receipt"}:
        errors.append("isolated-jobs")
    job = mapping(jobs.get("exact-revision-evidence"), "job", errors)
    snapshot = mapping(jobs.get("remote-snapshot"), "snapshot-job", errors)
    verifier = mapping(jobs.get("verify-isolated-receipt"), "verifier-job", errors)
    if (job.get("needs") != "remote-snapshot"
            or job.get("outputs") != {"artifact_id": "${{ steps.evidence-upload.outputs.artifact-id }}"}
            or snapshot.get("outputs") != {"artifact_id": "${{ steps.snapshot-upload.outputs.artifact-id }}"}
            or verifier.get("needs") != ["remote-snapshot", "exact-revision-evidence"]
            or verifier.get("if") != "${{ always() && needs.remote-snapshot.result == 'success' && needs.exact-revision-evidence.result == 'success' }}"):
        errors.append("isolated-job-dependencies")
    snapshot_steps = snapshot.get("steps")
    verifier_steps = verifier.get("steps")
    if not isinstance(snapshot_steps, list) or not isinstance(verifier_steps, list):
        errors.append("isolated-steps")
        snapshot_steps, verifier_steps = [], []
    if ("permissions" in snapshot or "permissions" in verifier
            or snapshot.get("runs-on") != "ubuntu-24.04" or verifier.get("runs-on") != "ubuntu-24.04"
            or len(snapshot_steps) != 3 or len(verifier_steps) != 7
            or snapshot_steps[0].get("uses") != CHECKOUT_ACTION
            or snapshot_steps[0].get("with", {}).get("ref") != "main"
            or verifier_steps[0].get("uses") != CHECKOUT_ACTION
            or verifier_steps[0].get("with", {}).get("ref") != "main"
            or verifier_steps[1].get("uses") != SETUP_PYTHON_ACTION
            or verifier_steps[1].get("with") != {"python-version": "3.12.14"}
            or snapshot_steps[2].get("id") != "snapshot-upload"
            or snapshot_steps[2].get("uses") != UPLOAD_ACTION
            or snapshot_steps[2].get("with", {}).get("path") != "${{ runner.temp }}/cycle293-snapshot/remote-ref-receipt.json"
            or verifier_steps[3].get("uses") != DOWNLOAD_ACTION
            or verifier_steps[4].get("uses") != DOWNLOAD_ACTION
            or verifier_steps[3].get("with", {}).get("artifact-ids") != "${{ needs.remote-snapshot.outputs.artifact_id }}"
            or verifier_steps[4].get("with", {}).get("artifact-ids") != "${{ needs.exact-revision-evidence.outputs.artifact_id }}"
            or verifier_steps[6].get("uses") != UPLOAD_ACTION):
        errors.append("isolated-artifact-contract")
    if snapshot_steps and (
        snapshot_steps[1].get("env") != {
            "CANDIDATE_REVISION": "${{ inputs.candidate_revision }}",
            "SNAPSHOT": "${{ runner.temp }}/cycle293-snapshot",
        }
        or 'python scripts/cycle293_authority.py remote-receipt --candidate "$CANDIDATE_REVISION"' not in snapshot_steps[1].get("run", "")
        or 'test "$(git rev-parse HEAD)" = "${{ github.workflow_sha }}"' not in snapshot_steps[1].get("run", "")
        or '[[ "$CANDIDATE_REVISION" =~ ^[0-9a-f]{40}$ ]]' not in snapshot_steps[1].get("run", "")
        or '${{ inputs.candidate_revision }}' in snapshot_steps[1].get("run", "")
    ):
        errors.append("trusted-snapshot-acquisition")
    if verifier_steps and (
        verifier_steps[2].get("env") != {
            "CANDIDATE_REVISION": "${{ inputs.candidate_revision }}",
            "TRUSTED_ROOT": "${{ runner.temp }}/cycle293-verifier-trusted",
        }
        or 'git fetch --no-tags origin om-research-operations:refs/remotes/origin/om-research-operations "$CANDIDATE_REVISION"' not in verifier_steps[2].get("run", "")
        or 'git checkout --detach "$CANDIDATE_REVISION"' not in verifier_steps[2].get("run", "")
        or 'cp scripts/cycle300_receipt_verifier.py "$TRUSTED_ROOT/receipt_verifier.py"' not in verifier_steps[2].get("run", "")
        # Exact, like step 2 above: the run-text scan never sees env blocks, so a
        # subset check here would let a credential back in past the scrub one job
        # over from where that is already enforced.
        or verifier_steps[5].get("env") != {
            "PYTHONPYCACHEPREFIX": "${{ runner.temp }}/cycle293-pycache-${{ inputs.candidate_revision }}",
            "TRUSTED_ROOT": "${{ runner.temp }}/cycle293-verifier-trusted",
        }
        or not any(line.startswith('/opt/hostedtoolcache/Python/3.12.14/x64/bin/python "$TRUSTED_ROOT/receipt_verifier.py" --snapshot ') for line in active_lines(verifier_steps[5].get("run", "")))
        or '--workflow-sha "${{ github.workflow_sha }}"' not in verifier_steps[5].get("run", "")
        or 'cycle293-run-start-receipt.json' not in verifier_steps[5].get("run", "")
    ):
        errors.append("trusted-isolated-verification")
    if "permissions" in job or job.get("timeout-minutes") != "20" or job.get("runs-on") != "ubuntu-24.04":
        errors.append("job-contract")
    # The runner context is unavailable in jobs.<job_id>.env, so the runner-scoped
    # paths are carried per step (see RUNNER_SCOPED_ENV) and only contexts valid at
    # job level remain here. A job-level "runner" reference fails workflow startup.
    expected_env = {
        "CANDIDATE_REVISION": "${{ inputs.candidate_revision }}",
        "AUTHORITY_SHA256": AUTHORITY_SHA256,
        "FINALIZER_SHA256": FINALIZER_SHA256,
        "AUTHORITY_BYTES": str(AUTHORITY_BYTES),
        "FINALIZER_BYTES": str(FINALIZER_BYTES),
        "COMMAND_OUTPUT_BYTES": "262144",
        "AGGREGATE_OUTPUT_BYTES": "2097152",
    }
    if job.get("env") != expected_env:
        errors.append("job-env")
    steps = job.get("steps")
    if type(steps) is not list or not all(type(step) is dict for step in steps):
        errors.append("steps")
        steps = []
    for step in steps:
        if type(step.get("run")) is not str:
            continue
        # Exact equality, not a subset: an extra key here would reintroduce a
        # credential past the scrub, and the run-text scan never sees env blocks.
        # The finalizer legitimately adds PRIOR_JOB_STATUS and is checked exactly
        # on its own below.
        expected = dict(RUNNER_SCOPED_ENV)
        if step.get("name") == "Atomically finalize evidence":
            expected["PRIOR_JOB_STATUS"] = "${{ job.status }}"
        if step.get("env") != expected:
            errors.append("step-runner-env")
            break
    names = [step.get("name") for step in steps]
    if len(names) != len(set(names)) or names[:1] != ["Checkout reviewed dispatcher from main"]:
        errors.append("step-order")
    if steps and (steps[0].get("with", {}).get("ref") != "main" or steps[0].get("uses") != CHECKOUT_ACTION):
        errors.append("checkout-main")
    for step in steps:
        uses = step.get("uses")
        if type(uses) is str and re.fullmatch(r"actions/[a-z-]+@[0-9a-f]{40}", uses) is None:
            errors.append("mutable-action-reference")
    setup = [step for step in steps if step.get("name") == "Set up Python"]
    if len(setup) != 1 or setup[0].get("uses") != SETUP_PYTHON_ACTION or setup[0].get("with") != {"python-version": "3.12.14"}:
        errors.append("python-action-lock")
    scripts = "\n".join(step.get("run", "") for step in steps if type(step.get("run")) is str)
    active = "\n".join(active_lines(scripts)).replace(TRUSTED_PYTHON + " ", "python ")
    if "python - <<" in scripts or "python3 - <<" in scripts:
        errors.append("inline-python-forbidden")
    for field in TRUSTED_FIELDS:
        if re.search(rf"(^|[; ])(?:export +)?{re.escape(field)}=", active, flags=re.MULTILINE):
            errors.append(f"trusted-field-assignment:{field}")
    if re.search(r"(^|[; ])(?:export +)?(?:GITHUB_TOKEN|GH_TOKEN)=", active, flags=re.MULTILINE):
        errors.append("credential-reintroduction")
    required = (
        '[[ "$CANDIDATE_REVISION" =~ ^[0-9a-f]{40}$ ]]',
        'git fetch --no-tags --depth=1 origin "$branch"',
        'remote-receipt --candidate "$CANDIDATE_REVISION"',
        'test "$resolved_head" = "$CANDIDATE_REVISION"',
        'git checkout --detach "$CANDIDATE_REVISION"',
        "git config --local --unset-all http.https://github.com/.extraheader",
        'python "$TRUSTED_ROOT/authority.py" verify-stage',
        'python "$TRUSTED_ROOT/authority.py" candidate',
        'python "$TRUSTED_ROOT/authority.py" credentials',
        'python "$TRUSTED_ROOT/finalize.py" finalize',
        "python -m unittest discover -s tests -p 'test_*.py' -v",
        "sha256sum -c -",
        "requirements-cycle296.lock",
        "--require-hashes --only-binary=:all:",
        "validation/cycle296-environment-lock.json",
        '--max-output-bytes "$COMMAND_OUTPUT_BYTES"',
        '--aggregate-max-bytes "$AGGREGATE_OUTPUT_BYTES"',
        '--prior-status "$PRIOR_JOB_STATUS"',
    )
    for token in required:
        if token not in active:
            errors.append(f"workflow-token:{token}")
    capture = (
        'python scripts/cycle293_authority.py dispatcher --operations-head "$operations_head" '
        '--repository "${{ github.repository }}" --ref "${{ github.ref }}" '
        '--workflow-sha "${{ github.workflow_sha }}" --checkout-head "$checkout_head" '
        '--remote-main "$remote_main" --checkout-tree "$checkout_tree" '
        '--output "$EVIDENCE/dispatcher-authority-proof.json"'
    )
    if capture not in active:
        errors.append("trusted-provenance-capture")
    relative_authority = [
        line for line in active_lines(scripts) if "python scripts/cycle293_authority.py" in line
    ]
    if len(relative_authority) != 2 or not relative_authority[0].startswith(
        "python scripts/cycle293_authority.py dispatcher "
    ) or not relative_authority[1].startswith("python scripts/cycle293_authority.py stage "):
        errors.append("relative-authority-boundary")
    if "python scripts/cycle293_finalize.py" in active:
        errors.append("relative-finalizer-boundary")
    stage_index = active.find('python scripts/cycle293_authority.py stage')
    checkout_index = active.find('git checkout --detach "$CANDIDATE_REVISION"')
    candidate_index = active.find('python "$TRUSTED_ROOT/authority.py" candidate')
    if min(stage_index, checkout_index, candidate_index) < 0 or not stage_index < candidate_index < checkout_index:
        errors.append("authority-stage-order")
    candidate_steps = {
        "Install candidate dependencies", "Compile and startup", "Focused trust and workbench gates",
        "Focused PNA evidence water and parallel gates", "Golden water byte comparison",
        "Full combined repository gate",
    }
    guard = 'python "$TRUSTED_ROOT/authority.py" verify-stage'
    credential = 'python "$TRUSTED_ROOT/authority.py" credentials'
    staging_steps = [
        step for step in steps if step.get("name") == "Authenticate and stage reviewed dispatcher modules"
    ]
    if len(staging_steps) != 1 or not any(
        line.startswith(guard) for line in active_lines(staging_steps[0].get("run", ""))
    ):
        errors.append("initial-stage-guard")
    for step in steps:
        run = step.get("run")
        if type(run) is not str:
            continue
        lines = active_lines(run)
        if "${{ inputs.candidate_revision }}" in run:
            errors.append("unsafe-input-interpolation")
        if "|| true" in run or "check=False" in run:
            errors.append("masked-command")
        if step.get("name") in candidate_steps:
            if any(line.startswith('python "$TRUSTED_ROOT/') for line in lines):
                errors.append(f"unqualified-trusted-launcher:{step.get('name')}")
            if any('"$TRUSTED_ROOT/' in line and 'python ' in line and not line.startswith(TRUSTED_PYTHON + ' ') for line in lines):
                errors.append(f"trusted-launcher-path:{step.get('name')}")
            normalized = [line.replace(TRUSTED_PYTHON + " ", "python ") for line in lines]
            if (
                not any(line.startswith(guard) for line in normalized)
                or credential not in normalized
                or "unset GITHUB_TOKEN GH_TOKEN" not in lines
            ):
                errors.append(f"candidate-guard:{step.get('name')}")
    bounded_lines = [line for line in active_lines(active) if 'python "$TRUSTED_ROOT/finalize.py" run ' in line]
    if not bounded_lines or any(
        '--max-output-bytes "$COMMAND_OUTPUT_BYTES"' not in line
        or '--aggregate-max-bytes "$AGGREGATE_OUTPUT_BYTES"' not in line
        or "--timeout-seconds " not in line
        for line in bounded_lines
    ):
        errors.append("bounded-command-contract")
    install_steps = [step for step in steps if step.get("name") == "Install candidate dependencies"]
    if len(install_steps) != 1 or (
        'python "$TRUSTED_ROOT/finalize.py" environment --lock validation/cycle296-environment-lock.json '
        '--output "$EVIDENCE/environment.json"'
    ) not in install_steps[0].get("run", "").replace(TRUSTED_PYTHON + " ", "python "):
        errors.append("environment-verification")
    finalize = [step for step in steps if step.get("name") == "Atomically finalize evidence"]
    if len(finalize) != 1 or finalize[0].get("if") != "${{ always() }}":
        errors.append("finalizer-step")
    elif finalize[0].get("env") != {
        **RUNNER_SCOPED_ENV, "PRIOR_JOB_STATUS": "${{ job.status }}",
    }:
        errors.append("prior-status")
    if finalize and any(line.startswith('python "$TRUSTED_ROOT/') for line in active_lines(finalize[0].get("run", ""))):
        errors.append("unqualified-finalizer-launcher")
    upload = [step for step in steps if step.get("name") == "Upload immutable exact-revision evidence"]
    if (
        len(upload) != 1 or upload[0].get("if") != "${{ always() }}"
        or upload[0].get("id") != "evidence-upload"
        or upload[0].get("uses") != UPLOAD_ACTION
        or upload[0].get("with", {}).get("path") != "${{ runner.temp }}/cycle293-evidence"
        or upload[0].get("with", {}).get("if-no-files-found") != "error"
    ):
        errors.append("artifact-contract")
    required_artifacts = (
        "remote-ref-receipt.json", "environment.json", "install.log", "install.json", "compile.log", "compile.json",
        "startup.log", "startup.json", "trust-focused.log", "trust-focused.json",
        "workbench-focused.log", "workbench-focused.json", "pna-evidence-water.log",
        "pna-evidence-water.json", "parallel-integration.log", "parallel-integration.json",
        "water-output.log", "water-output.json", "water-golden.log", "water-golden.json",
        "full-suite.log", "full-suite.json",
    )
    finalizer_run = finalize[0].get("run", "") if finalize else ""
    if "--contract cycle296-exact-operational" not in finalizer_run or any(
        f"--required {name}" not in finalizer_run for name in required_artifacts
    ):
        errors.append("operational-evidence-contract")
    validate_modules(root, errors)
    validate_workflow_pins(text, root, errors)
    return sorted(set(errors))


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        return 2
    path = Path(argv[1])
    errors = validate_text(path.read_text(encoding="utf-8"), path.parent.parent.parent)
    if errors:
        print("cycle293 dispatcher invalid: " + ", ".join(errors), file=sys.stderr)
        return 1
    print("cycle293 immutable staged dispatcher contract PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
