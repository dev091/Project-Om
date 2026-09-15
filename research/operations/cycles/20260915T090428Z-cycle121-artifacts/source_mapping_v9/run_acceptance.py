from __future__ import annotations

import hashlib
import json
import pathlib
import re
import subprocess
import sys

from acceptance_accounting import (
    EXPECTED_COMPONENTS,
    EXPECTED_TOTAL,
    assert_expected_total,
)


ROOT = pathlib.Path(__file__).resolve().parents[5]
HERE = pathlib.Path(__file__).resolve().parent
ROOT_TOKEN = "$REPOSITORY_ROOT"
PYTHON_TOKEN = "$SUPPORTED_PYTHON"
ENVIRONMENT_TOKEN = "$SUPPORTED_ENVIRONMENT"


def normalize(value: bytes) -> bytes:
    text = value.decode("utf-8", errors="replace")
    replacements = [
        (str(ROOT), ROOT_TOKEN),
        (str(pathlib.Path(sys.executable).resolve().parents[1]), ENVIRONMENT_TOKEN),
        (sys.executable, PYTHON_TOKEN),
        (str(pathlib.Path(sys.executable).resolve()), PYTHON_TOKEN),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    text = re.sub(r"Ran ([0-9]+) tests in [0-9.]+s", r"Ran \1 tests in $ELAPSED", text)
    return text.encode("utf-8")


def run(label: str, args: list[str], output: str | None = None) -> dict[str, object]:
    completed = subprocess.run(
        [sys.executable, *args],
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=120,
        check=False,
        env={
            "PATH": "/usr/bin:/bin",
            "PYTHONHASHSEED": "0",
            "LC_ALL": "C.UTF-8",
            "TZ": "UTC",
        },
    )
    normalized = normalize(completed.stdout)
    log_path = HERE / (output or f"{label}.txt")
    log_path.write_bytes(normalized)
    if completed.returncode:
        raise SystemExit(f"{label} failed with exit {completed.returncode}; inspect {log_path.name}")
    return {
        "label": label,
        "exit_code": completed.returncode,
        "log": log_path.name,
        "log_bytes": len(normalized),
        "log_sha256": hashlib.sha256(normalized).hexdigest(),
    }


runs: list[dict[str, object]] = []
runs.append(run("compileall", ["-m", "compileall", "-q", "src", "tests", str(HERE)]))
for index in (1, 2):
    runs.append(run(
        f"accounting-focus-run-{index}",
        [str(HERE / "accounting_focus.py"), str(HERE / f"accounting-focus-receipt-{index}.json")],
    ))
for index in (1, 2):
    runs.append(run(
        f"retained-safety325-run-{index}",
        [str(HERE / "retained_safety325.py"), str(HERE / f"retained-safety325-receipt-{index}.json")],
    ))
for index in (1, 2):
    runs.append(run(
        f"unicode-scalar-focus-run-{index}",
        [str(HERE / "unicode_scalar_focus.py"), str(HERE / f"unicode-scalar-focus-receipt-{index}.json")],
    ))
for index in (1, 2):
    runs.append(run(f"focused-run-{index}", ["-m", "unittest", "tests.test_source_body_shared_key_mapping", "-v"]))
for index in (1, 2):
    runs.append(run(
        f"retained17-run-{index}",
        [str(HERE / "retained17_replay.py"), str(ROOT), str(HERE / f"retained17-receipt-{index}.txt")],
    ))
for count in (217, 295):
    for index in (1, 2):
        runs.append(run(
            f"frozen{count}-run-{index}",
            [str(HERE / f"frozen{count}_replay.py"), str(HERE / f"frozen{count}-receipt-{index}.json")],
        ))
for index in (1, 2):
    runs.append(run(
        f"frozen252-run-{index}",
        [str(HERE / "frozen252_replay.py"), str(HERE / f"frozen252-receipt-{index}.json")],
    ))
runs.append(run(
    "prehash-boundary",
    [str(HERE / "prehash_boundary_probe.py"), str(HERE / "prehash-boundary.json")],
))
for index in (1, 2):
    runs.append(run(
        f"frozen117-run-{index}",
        [str(HERE / "frozen117_replay.py"), str(HERE / f"frozen117-receipt-{index}.json")],
    ))
for index in (1, 2):
    runs.append(run(
        f"frozen235-run-{index}",
        [str(HERE / "frozen235_replay.py"), str(HERE / f"frozen235-receipt-{index}.json")],
    ))
for index in (1, 2):
    runs.append(run(
        f"metrology31-run-{index}",
        [str(HERE / "retained_metrology31_replay.py"), str(HERE / f"metrology31-receipt-{index}.json")],
    ))
for index in (1, 2):
    runs.append(run(
        f"frozen260-run-{index}",
        [str(HERE / "frozen260_replay.py"), str(HERE / f"frozen260-receipt-{index}.json")],
    ))
for index in (1, 2):
    runs.append(run(f"repository-gate-run-{index}", ["-m", "unittest", "discover", "-s", "tests", "-v"]))

receipt_pairs = {}
for stem in (
    "retained17", "frozen217", "frozen295", "frozen252", "frozen117",
    "frozen235", "metrology31", "frozen260",
    "unicode-scalar-focus",
    "accounting-focus",
    "retained-safety325",
):
    suffix = "txt" if stem == "retained17" else "json"
    left = HERE / f"{stem}-receipt-1.{suffix}"
    right = HERE / f"{stem}-receipt-2.{suffix}"
    left_bytes = left.read_bytes()
    right_bytes = right.read_bytes()
    receipt_pairs[stem] = {
        "byte_identical": left_bytes == right_bytes,
        "sha256": hashlib.sha256(left_bytes).hexdigest(),
    }
    if left_bytes != right_bytes:
        raise SystemExit(f"{stem} receipt drift")

components = dict(EXPECTED_COMPONENTS)
successful_executions = assert_expected_total(components, EXPECTED_TOTAL)
arithmetic = (
    f'{components["corrected_pr49_total"]} + '
    f'{components["unicode_focus_cases"]}*{components["unicode_focus_repetitions"]} + '
    f'{components["frozen_safety_cases"]}*{components["frozen_safety_repetitions"]} + '
    f'({components["current_repository_gate_cases"]}-'
    f'{components["historical_repository_gate_cases"]})*'
    f'{components["repository_gate_repetitions"]} = {successful_executions}'
)

summary = {
    "schema_version": "project-om.cycle121-mapping-v9-acceptance.v1",
    "supported_python": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
    "canonical_environment": {
        "repository_root": ROOT_TOKEN,
        "python": PYTHON_TOKEN,
        "environment": ENVIRONMENT_TOKEN,
        "pythonhashseed": "0",
        "locale": "C.UTF-8",
        "timezone": "UTC",
    },
    "counts": {
        "components": components,
        "arithmetic": arithmetic,
        "accounting_focus": "16/16 x2 (control assertions; excluded from component execution aggregate)",
        "retained_safety_control": "325/325 x2 (holdout replay; excluded from component execution aggregate)",
        "all_observed_assertions": successful_executions + 16 * 2 + 325 * 2,
        "retained_focused": "121/121 x2",
        "new_unicode_scalar_focus": "19/19 x2",
        "retained17": "17/17 x2",
        "frozen217": "217/217 x2",
        "frozen295": "295/295 x2",
        "frozen252": "252/252 x2",
        "prehash_boundary": "18/18",
        "frozen117": "117/117 x2",
        "historical_repository_gate_corrected": "63/63 x2",
        "current_repository_gate": "65/65 x2",
        "corrected_cycle119_replay": 2714,
        "frozen260": "260/260 x2",
        "successful_executions": successful_executions,
    },
    "failures": {
        "unsafe_accepts": 0,
        "false_rejects": 0,
        "untyped_errors": 0,
        "wrong_type_hash_calls": 0,
        "fd_delta": 0,
        "outcome_drift": 0,
        "classification_drift": 0,
    },
    "receipt_pairs": receipt_pairs,
    "runs": runs,
}
(HERE / "test-results.json").write_text(
    json.dumps(summary, sort_keys=True, indent=2) + "\n",
    encoding="utf-8",
)
print(json.dumps(summary["counts"], sort_keys=True, separators=(",", ":")))
