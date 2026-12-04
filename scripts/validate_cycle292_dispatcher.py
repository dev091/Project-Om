from __future__ import annotations

import ast
import sys
from pathlib import Path
from typing import Any

import yaml


WORKFLOW = ".github/workflows/cycle292-exact-revision-dispatch.yml"
AUTHORITY = "scripts/cycle292_authority.py"
FINALIZER = "scripts/cycle292_finalize.py"


def mapping(value: Any, code: str, errors: list[str]) -> dict[str, Any]:
    if type(value) is not dict:
        errors.append(code)
        return {}
    return value


def validate_modules(root: Path, errors: list[str]) -> None:
    for relative in (AUTHORITY, FINALIZER):
        try:
            tree = ast.parse((root / relative).read_text(encoding="utf-8"))
        except (OSError, SyntaxError):
            errors.append(f"module-invalid:{relative}")
            continue
        # Syntax is parsed here; security behavior is exercised directly in the
        # typed-module regression suite instead of inferred from substrings.
    authority_text = (root / AUTHORITY).read_text(encoding="utf-8")
    finalizer_text = (root / FINALIZER).read_text(encoding="utf-8")
    for token in ("@dataclass(frozen=True", "check=True", "DISPATCH_AUTHORITY_REVISION_MISMATCH", "RECORDS_NOT_ANCESTOR", "UNVERIFIED_0_OF_4"):
        if token not in authority_text:
            errors.append(f"authority-contract-missing:{token}")
    for token in ("atomic_write", "FAIL_PREVIOUS_STEP", "FAIL_DIRTY", "FAIL_MISSING_EVIDENCE", "checksums.json"):
        if token not in finalizer_text:
            errors.append(f"finalizer-contract-missing:{token}")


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
        "group": "cycle292-exact-revision-${{ inputs.candidate_revision }}",
        "cancel-in-progress": "false",
    }:
        errors.append("concurrency")
    jobs = mapping(top.get("jobs"), "jobs", errors)
    if set(jobs) != {"exact-revision-evidence"}:
        errors.append("single-job")
    job = mapping(jobs.get("exact-revision-evidence"), "job", errors)
    if "permissions" in job or job.get("timeout-minutes") != "20":
        errors.append("job-contract")
    steps = job.get("steps")
    if type(steps) is not list or not all(type(s) is dict for s in steps):
        errors.append("steps")
        steps = []
    names = [s.get("name") for s in steps]
    if len(names) != len(set(names)) or names[:1] != ["Checkout reviewed dispatcher from main"]:
        errors.append("step-order")
    if steps and steps[0].get("with", {}).get("ref") != "main":
        errors.append("checkout-main")
    scripts = "\n".join(s.get("run", "") for s in steps if type(s.get("run")) is str)
    active_scripts = "\n".join(
        line.strip() for line in scripts.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    )
    if "python - <<" in scripts or "python3 - <<" in scripts:
        errors.append("inline-python-forbidden")
    for token in (
        "python scripts/cycle292_authority.py dispatcher",
        "python scripts/cycle292_authority.py candidate",
        "python scripts/cycle292_finalize.py",
        '[[ "$CANDIDATE_REVISION" =~ ^[0-9a-f]{40}$ ]]',
        'git fetch --no-tags --depth=1 origin "$CANDIDATE_REVISION"',
        'test "$resolved_head" = "$CANDIDATE_REVISION"',
        "export REMOTE_MAIN=",
        'git checkout --detach "$CANDIDATE_REVISION"',
        "git config --local --unset-all http.https://github.com/.extraheader",
        "python -m unittest discover -s tests -p 'test_*.py' -v",
    ):
        if token not in active_scripts:
            errors.append(f"workflow-token:{token}")
    candidate_index = active_scripts.find("python scripts/cycle292_authority.py candidate")
    checkout_index = active_scripts.find('git checkout --detach "$CANDIDATE_REVISION"')
    if candidate_index < 0 or checkout_index < 0 or candidate_index > checkout_index:
        errors.append("authority-before-checkout")
    for step in steps:
        run = step.get("run")
        if type(run) is str and "${{ inputs.candidate_revision }}" in run:
            errors.append("unsafe-input-interpolation")
        if type(run) is str and ("|| true" in run or "check=False" in run):
            errors.append("masked-command")
    candidate_execution_steps = {
        "Install candidate dependencies",
        "Compile and startup",
        "Focused trust and workbench gates",
        "Focused PNA evidence water and parallel gates",
        "Golden water byte comparison",
        "Full combined repository gate",
    }
    for step in steps:
        if step.get("name") not in candidate_execution_steps:
            continue
        run = step.get("run", "")
        active = [line.strip() for line in run.splitlines() if line.strip() and not line.lstrip().startswith("#")]
        if "unset GITHUB_TOKEN GH_TOKEN" not in active or "python scripts/cycle292_authority.py credentials" not in active:
            errors.append(f"credential-guard:{step.get('name')}")
    after_scrub = active_scripts.split('git config --local --unset-all http.https://github.com/.extraheader', 1)
    if len(after_scrub) != 2:
        errors.append("credential-scrub-order")
    else:
        for forbidden in ("export GITHUB_TOKEN=", "export GH_TOKEN=", "git config --local http.https://github.com/.extraheader"):
            if forbidden in after_scrub[1]:
                errors.append("credential-reintroduction")
    upload = [s for s in steps if s.get("name") == "Upload immutable exact-revision evidence"]
    if len(upload) != 1 or upload[0].get("if") != "${{ always() }}" or upload[0].get("uses") != "actions/upload-artifact@v4" or upload[0].get("with", {}).get("if-no-files-found") != "error":
        errors.append("artifact-contract")
    validate_modules(root, errors)
    return sorted(set(errors))


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        return 2
    path = Path(argv[1])
    errors = validate_text(path.read_text(encoding="utf-8"), path.parent.parent.parent)
    if errors:
        print("cycle292 dispatcher invalid: " + ", ".join(errors), file=sys.stderr)
        return 1
    print("cycle292 typed dispatcher contract PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
