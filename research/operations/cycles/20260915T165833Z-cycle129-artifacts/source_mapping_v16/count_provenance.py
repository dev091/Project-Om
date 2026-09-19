from __future__ import annotations

import hashlib
import json
import re


class CountProvenanceError(ValueError):
    """Typed failure at the v16 executed-count boundary."""


MAX_DOCUMENT_BYTES = 64 * 1024
MAX_COUNT = 1_000_000
MAX_TOTAL = 10_000_000
_HEX40 = re.compile(r"[0-9a-f]{40}\Z")
_HEX64 = re.compile(r"[0-9a-f]{64}\Z")
_RUN = re.compile(r"cycle129-repository-gate-[12]\Z")
_GATE_LINE = re.compile(rb"Ran ([0-9]+) tests in \$ELAPSED\n")
_SOURCE_PATH = "research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15/retained-mapping-run-1.txt"
_SOURCE_BYTES = 1016
_SOURCE_SHA256 = "dfd327fefa6222a5ad6218a36716ee7af099fce2324e877aab9637b8c3bcb284"
_SOURCE_GIT_BLOB_SHA1 = "f2b99eccf5e963cf2af94b528b6bbc528a01444b"
_GATE_KEYS = frozenset((
    "schema", "candidate_head", "candidate_tree", "run_id", "command",
    "command_sha256", "log_path", "log_bytes", "log_sha256",
    "log_git_blob_sha1", "declared_tests", "passed_tests", "exit_code",
))
_COMPONENT_KEYS = frozenset((
    "schema", "candidate_head", "candidate_tree", "source_receipt_path",
    "source_receipt_bytes", "source_receipt_sha256", "source_receipt_git_blob_sha1",
))
_SOURCE_COMPONENT_KEYS = frozenset((
    "corrected_pr49_total", "current_repository_gate_cases",
    "frozen_safety_cases", "frozen_safety_repetitions",
    "historical_repository_gate_cases", "remediation_focus_cases",
    "remediation_focus_repetitions", "repository_gate_repetitions",
    "unicode_focus_cases", "unicode_focus_repetitions",
))


def _object_pairs(pairs):
    result = {}
    for key, value in pairs:
        if type(key) is not str:
            raise CountProvenanceError("DOCUMENT_KEY_STRING_REQUIRED")
        if key in result:
            raise CountProvenanceError("DOCUMENT_DUPLICATE_KEY")
        result[key] = value
    return result


def _json_object(raw: bytes, expected_keys: frozenset[str], schema: str) -> dict:
    if type(raw) is not bytes:
        raise CountProvenanceError("DOCUMENT_BYTES_REQUIRED")
    if not raw or len(raw) > MAX_DOCUMENT_BYTES:
        raise CountProvenanceError("DOCUMENT_BYTES_OUT_OF_RANGE")
    try:
        text = raw.decode("utf-8", "strict")
    except UnicodeDecodeError as exc:
        raise CountProvenanceError("DOCUMENT_UTF8_REQUIRED") from exc
    try:
        value = json.loads(
            text,
            object_pairs_hook=_object_pairs,
            parse_float=lambda _: (_ for _ in ()).throw(
                CountProvenanceError("DOCUMENT_FLOAT_FORBIDDEN")
            ),
            parse_constant=lambda _: (_ for _ in ()).throw(
                CountProvenanceError("DOCUMENT_NONFINITE_FORBIDDEN")
            ),
        )
    except CountProvenanceError:
        raise
    except (json.JSONDecodeError, UnicodeError, RecursionError) as exc:
        raise CountProvenanceError("DOCUMENT_JSON_REQUIRED") from exc
    if type(value) is not dict:
        raise CountProvenanceError("DOCUMENT_OBJECT_REQUIRED")
    for key in value:
        if type(key) is not str:
            raise CountProvenanceError("DOCUMENT_KEY_STRING_REQUIRED")
    if frozenset(value) != expected_keys:
        raise CountProvenanceError("DOCUMENT_KEYS_MISMATCH")
    if type(value["schema"]) is not str or value["schema"] != schema:
        raise CountProvenanceError("DOCUMENT_SCHEMA_MISMATCH")
    return value


def _exact_int(value: object, label: str, upper: int = MAX_COUNT) -> int:
    if type(value) is not int:
        raise CountProvenanceError(f"{label}_INTEGER_REQUIRED")
    if value < 0 or value > upper:
        raise CountProvenanceError(f"{label}_OUT_OF_RANGE")
    return value


def _exact_string(value: object, label: str) -> str:
    if type(value) is not str:
        raise CountProvenanceError(f"{label}_STRING_REQUIRED")
    return value


def _hex(value: object, regex: re.Pattern[str], label: str) -> str:
    text = _exact_string(value, label)
    if regex.fullmatch(text) is None:
        raise CountProvenanceError(f"{label}_LOWER_HEX_REQUIRED")
    return text


def git_blob_sha1(raw: bytes) -> str:
    if type(raw) is not bytes:
        raise CountProvenanceError("LOG_BYTES_REQUIRED")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def parse_repository_gate_count(log_raw: bytes) -> int:
    if type(log_raw) is not bytes:
        raise CountProvenanceError("LOG_BYTES_REQUIRED")
    if not log_raw or len(log_raw) > MAX_DOCUMENT_BYTES:
        raise CountProvenanceError("LOG_BYTES_OUT_OF_RANGE")
    matches = _GATE_LINE.findall(log_raw)
    if len(matches) != 1 or b"OK\n" not in log_raw or not log_raw.endswith(b"exit_code=0\n"):
        raise CountProvenanceError("GATE_LOG_FORMAT_MISMATCH")
    if b"FAILED" in log_raw or b"ERROR" in log_raw:
        raise CountProvenanceError("GATE_LOG_NOT_SUCCESSFUL")
    try:
        count = int(matches[0].decode("ascii"))
    except (UnicodeError, ValueError) as exc:
        raise CountProvenanceError("GATE_COUNT_INTEGER_REQUIRED") from exc
    return _exact_int(count, "GATE_COUNT")


def _retained_source(raw: bytes) -> dict:
    if type(raw) is not bytes:
        raise CountProvenanceError("SOURCE_RECEIPT_BYTES_REQUIRED")
    if not raw or len(raw) > MAX_DOCUMENT_BYTES:
        raise CountProvenanceError("SOURCE_RECEIPT_BYTES_OUT_OF_RANGE")
    lines = raw.splitlines()
    if len(lines) != 2 or lines[1] != b"exit_code=0":
        raise CountProvenanceError("SOURCE_RECEIPT_FORMAT_MISMATCH")
    try:
        value = json.loads(
            lines[0].decode("utf-8", "strict"),
            object_pairs_hook=_object_pairs,
            parse_float=lambda _: (_ for _ in ()).throw(
                CountProvenanceError("DOCUMENT_FLOAT_FORBIDDEN")
            ),
            parse_constant=lambda _: (_ for _ in ()).throw(
                CountProvenanceError("DOCUMENT_NONFINITE_FORBIDDEN")
            ),
        )
    except CountProvenanceError:
        raise
    except (json.JSONDecodeError, UnicodeError, RecursionError) as exc:
        raise CountProvenanceError("SOURCE_RECEIPT_JSON_REQUIRED") from exc
    if type(value) is not dict or type(value.get("components")) is not dict:
        raise CountProvenanceError("SOURCE_RECEIPT_OBJECT_REQUIRED")
    components = value["components"]
    if frozenset(components) != _SOURCE_COMPONENT_KEYS:
        raise CountProvenanceError("SOURCE_COMPONENT_SET_MISMATCH")
    for key, item in components.items():
        _exact_int(item, "SOURCE_COMPONENT")
    for key in ("successful_executions", "all_observed_assertions"):
        if key not in value:
            raise CountProvenanceError("SOURCE_TOTAL_MISSING")
        _exact_int(value[key], "SOURCE_TOTAL", MAX_TOTAL)
    return value


def validate_gate_receipt(receipt_raw: bytes, log_raw: bytes) -> dict:
    receipt = _json_object(receipt_raw, _GATE_KEYS, "project-om.repository-gate-receipt.v16")
    head = _hex(receipt["candidate_head"], _HEX40, "CANDIDATE_HEAD")
    tree = _hex(receipt["candidate_tree"], _HEX40, "CANDIDATE_TREE")
    run_id = _exact_string(receipt["run_id"], "RUN_ID")
    if _RUN.fullmatch(run_id) is None:
        raise CountProvenanceError("RUN_ID_MISMATCH")
    command = _exact_string(receipt["command"], "COMMAND")
    if command != "python3 -m unittest discover -s tests -q":
        raise CountProvenanceError("COMMAND_MISMATCH")
    command_sha = _hex(receipt["command_sha256"], _HEX64, "COMMAND_SHA256")
    if command_sha != hashlib.sha256(command.encode("utf-8")).hexdigest():
        raise CountProvenanceError("COMMAND_IDENTITY_MISMATCH")
    path = _exact_string(receipt["log_path"], "LOG_PATH")
    expected_path = f"research/operations/cycles/20260915T165833Z-cycle129-artifacts/source_mapping_v16/repository-gate-run-{run_id[-1]}.txt"
    if path != expected_path:
        raise CountProvenanceError("LOG_PATH_MISMATCH")
    if _exact_int(receipt["log_bytes"], "LOG_BYTES") != len(log_raw):
        raise CountProvenanceError("LOG_IDENTITY_MISMATCH")
    if _hex(receipt["log_sha256"], _HEX64, "LOG_SHA256") != hashlib.sha256(log_raw).hexdigest():
        raise CountProvenanceError("LOG_IDENTITY_MISMATCH")
    if _hex(receipt["log_git_blob_sha1"], _HEX40, "LOG_GIT_BLOB_SHA1") != git_blob_sha1(log_raw):
        raise CountProvenanceError("LOG_IDENTITY_MISMATCH")
    parsed = parse_repository_gate_count(log_raw)
    declared = _exact_int(receipt["declared_tests"], "DECLARED_TESTS")
    passed = _exact_int(receipt["passed_tests"], "PASSED_TESTS")
    exit_code = _exact_int(receipt["exit_code"], "EXIT_CODE", 255)
    if exit_code != 0 or declared != parsed or passed != parsed:
        raise CountProvenanceError("GATE_RECEIPT_COUNT_MISMATCH")
    return {"candidate_head": head, "candidate_tree": tree, "run_id": run_id, "count": parsed}


def derive_accounting(
    component_raw: bytes,
    source_receipt_raw: bytes,
    gate_pairs: list[tuple[bytes, bytes]],
) -> dict:
    component = _json_object(
        component_raw, _COMPONENT_KEYS, "project-om.retained-components-receipt.v16"
    )
    head = _hex(component["candidate_head"], _HEX40, "CANDIDATE_HEAD")
    tree = _hex(component["candidate_tree"], _HEX40, "CANDIDATE_TREE")
    source_path = _exact_string(component["source_receipt_path"], "SOURCE_RECEIPT_PATH")
    if source_path != _SOURCE_PATH:
        raise CountProvenanceError("SOURCE_RECEIPT_PATH_MISMATCH")
    if (
        component["source_receipt_bytes"] != _SOURCE_BYTES
        or component["source_receipt_sha256"] != _SOURCE_SHA256
        or component["source_receipt_git_blob_sha1"] != _SOURCE_GIT_BLOB_SHA1
    ):
        raise CountProvenanceError("SOURCE_RECEIPT_AUTHORITY_MISMATCH")
    if _exact_int(component["source_receipt_bytes"], "SOURCE_RECEIPT_BYTES", MAX_DOCUMENT_BYTES) != len(source_receipt_raw):
        raise CountProvenanceError("SOURCE_RECEIPT_IDENTITY_MISMATCH")
    if _hex(component["source_receipt_sha256"], _HEX64, "SOURCE_RECEIPT_SHA256") != hashlib.sha256(source_receipt_raw).hexdigest():
        raise CountProvenanceError("SOURCE_RECEIPT_IDENTITY_MISMATCH")
    if _hex(component["source_receipt_git_blob_sha1"], _HEX40, "SOURCE_RECEIPT_GIT_BLOB_SHA1") != git_blob_sha1(source_receipt_raw):
        raise CountProvenanceError("SOURCE_RECEIPT_IDENTITY_MISMATCH")
    retained = _retained_source(source_receipt_raw)
    source_components = retained["components"]
    historical = source_components["historical_repository_gate_cases"]
    repetitions = source_components["repository_gate_repetitions"]
    stale_current = source_components["current_repository_gate_cases"]
    stale_delta = stale_current - historical
    if stale_delta < 0:
        raise CountProvenanceError("SOURCE_REPOSITORY_GATE_REGRESSION")
    stale_gate_execution_component = stale_delta * repetitions
    stale_gate_assertion_component = stale_current * repetitions
    old_exec = _exact_int(retained["successful_executions"], "SOURCE_EXECUTIONS", MAX_TOTAL)
    old_assertions = _exact_int(retained["all_observed_assertions"], "SOURCE_ASSERTIONS", MAX_TOTAL)
    if old_exec < stale_gate_execution_component or old_assertions < stale_gate_assertion_component:
        raise CountProvenanceError("SOURCE_TOTAL_INCONSISTENT")
    base_exec = old_exec - stale_gate_execution_component
    base_assertions = old_assertions - stale_gate_assertion_component
    if type(gate_pairs) is not list or len(gate_pairs) != 2:
        raise CountProvenanceError("GATE_PAIR_SET_MISMATCH")
    validated = [validate_gate_receipt(receipt, log) for receipt, log in gate_pairs]
    if len({item["run_id"] for item in validated}) != 2:
        raise CountProvenanceError("GATE_RUN_ID_DUPLICATE")
    if any(item["candidate_head"] != head or item["candidate_tree"] != tree for item in validated):
        raise CountProvenanceError("CANDIDATE_LINKAGE_MISMATCH")
    counts = {item["count"] for item in validated}
    if len(counts) != 1:
        raise CountProvenanceError("GATE_COUNT_CONFLICT")
    current = counts.pop()
    if current < historical:
        raise CountProvenanceError("REPOSITORY_GATE_REGRESSION")
    if repetitions != len(validated):
        raise CountProvenanceError("GATE_REPETITION_MISMATCH")
    delta = current - historical
    executions = base_exec + delta * repetitions
    assertions = base_assertions + current * repetitions
    if executions > MAX_TOTAL or assertions > MAX_TOTAL:
        raise CountProvenanceError("DERIVED_TOTAL_OUT_OF_RANGE")
    return {
        "repository_gate_cases": current,
        "repository_gate_repetitions": repetitions,
        "component_executions": executions,
        "observed_assertions": assertions,
        "candidate_head": head,
        "candidate_tree": tree,
    }
