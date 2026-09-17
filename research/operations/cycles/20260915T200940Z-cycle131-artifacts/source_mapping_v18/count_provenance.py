from __future__ import annotations

import hashlib
import json
import re


class CountProvenanceError(ValueError):
    """Typed failure at the v18 executed-count boundary."""


MAX_DOCUMENT_BYTES = 64 * 1024
MAX_COUNT = 1_000_000
MAX_TOTAL = 10_000_000
_HEX40 = re.compile(r"[0-9a-f]{40}\Z")
_HEX64 = re.compile(r"[0-9a-f]{64}\Z")
_RUN = re.compile(r"cycle131-repository-gate-[12]\Z")
_CANONICAL_GATE_LOG = re.compile(
    rb"\A-{70}\nRan ([0-9]+) tests in \$ELAPSED\n\nOK\n\nexit_code=0\n\Z"
)
_SOURCE_PATH = (
    "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
    "source_mapping_v15/retained-mapping-run-1.txt"
)
_SOURCE_BYTES = 1016
_SOURCE_SHA256 = "dfd327fefa6222a5ad6218a36716ee7af099fce2324e877aab9637b8c3bcb284"
_SOURCE_GIT_BLOB_SHA1 = "f2b99eccf5e963cf2af94b528b6bbc528a01444b"
_CANDIDATE_HEAD = "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac"
_CANDIDATE_TREE = "45d87346493ef80c62ebe0fb33aafc67415e0748"
_EXECUTION_SOURCE_COMMIT = "921081973d39c380ccfdd92c2edb98348bd89d89"
_EXECUTION_SOURCE_TREE = "6cb7a9efed0f63046c3c2c54588d635ea498d204"
_COMMAND = "python3 -m unittest discover -s tests -q"
_COMMAND_TARGET_PATH = "tests"
_COMMAND_TARGET_GIT_TREE_SHA1 = "6900dbc40b2a45bd7322dde138179c5b6730821c"
_LOG_PATH = (
    "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
    "source_mapping_v18/repository-gate-run-{run}.txt"
)
_INVENTORY_PATH = (
    "research/operations/cycles/20260915T200940Z-cycle131-artifacts/"
    "source_mapping_v18/test-inventory.json"
)
_INVENTORY_BYTES = 12545
_INVENTORY_SHA256 = "d8705250db5f7038ee2eaffb7fc4c17ee1f1d22ca07bab6c5bddd0f7acdb8ccb"
_INVENTORY_GIT_BLOB_SHA1 = "475f8ff3d165277dc3339a2f9223323c729a2b8e"
_GATE_KEYS = frozenset((
    "schema", "candidate_head", "candidate_tree", "execution_source_commit",
    "execution_source_tree", "run_id", "command", "command_sha256",
    "command_target_path", "command_target_git_tree_sha1", "log_path",
    "log_bytes", "log_sha256", "log_git_blob_sha1", "declared_tests",
    "passed_tests", "exit_code", "inventory_path", "inventory_bytes",
    "inventory_sha256", "inventory_git_blob_sha1",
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
_INVENTORY_KEYS = frozenset((
    "schema", "execution_source_commit", "execution_source_tree", "command",
    "command_sha256", "command_target_path", "command_target_git_tree_sha1", "files",
))
_INVENTORY_FILE_KEYS = frozenset((
    "path", "mode", "git_blob_sha1", "test_definitions",
))
_TEST_FILE = re.compile(r"test_[a-z0-9_]+\.py\Z")
_TEST_DEFINITION = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\.test_[A-Za-z0-9_]+\Z")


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
    except (json.JSONDecodeError, UnicodeError, RecursionError, ValueError) as exc:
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


def _preflight_bytes(raw: object, label: str) -> bytes:
    if type(raw) is not bytes:
        raise CountProvenanceError(f"{label}_BYTES_REQUIRED")
    if not raw or len(raw) > MAX_DOCUMENT_BYTES:
        raise CountProvenanceError(f"{label}_BYTES_OUT_OF_RANGE")
    return raw


def parse_repository_gate_count(log_raw: bytes) -> int:
    _preflight_bytes(log_raw, "LOG")
    match = _CANONICAL_GATE_LOG.fullmatch(log_raw)
    if match is None:
        raise CountProvenanceError("GATE_LOG_FORMAT_MISMATCH")
    try:
        count = int(match.group(1).decode("ascii"))
    except (UnicodeError, ValueError) as exc:
        raise CountProvenanceError("GATE_COUNT_INTEGER_REQUIRED") from exc
    return _exact_int(count, "GATE_COUNT")


def _retained_source(raw: bytes) -> dict:
    _preflight_bytes(raw, "SOURCE_RECEIPT")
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
    except (json.JSONDecodeError, UnicodeError, RecursionError, ValueError) as exc:
        raise CountProvenanceError("SOURCE_RECEIPT_JSON_REQUIRED") from exc
    if type(value) is not dict or type(value.get("components")) is not dict:
        raise CountProvenanceError("SOURCE_RECEIPT_OBJECT_REQUIRED")
    components = value["components"]
    if frozenset(components) != _SOURCE_COMPONENT_KEYS:
        raise CountProvenanceError("SOURCE_COMPONENT_SET_MISMATCH")
    for item in components.values():
        _exact_int(item, "SOURCE_COMPONENT")
    for key in ("successful_executions", "all_observed_assertions"):
        if key not in value:
            raise CountProvenanceError("SOURCE_TOTAL_MISSING")
        _exact_int(value[key], "SOURCE_TOTAL", MAX_TOTAL)
    return value


def _authority_identity(value: object, expected: str, label: str) -> str:
    identity = _hex(value, _HEX40, label)
    if identity != expected:
        raise CountProvenanceError(f"{label}_AUTHORITY_MISMATCH")
    return identity


def _inventory_count(inventory_raw: bytes) -> int:
    inventory = _json_object(
        inventory_raw, _INVENTORY_KEYS, "project-om.repository-test-inventory.v18"
    )
    _authority_identity(
        inventory["execution_source_commit"], _EXECUTION_SOURCE_COMMIT,
        "EXECUTION_SOURCE_COMMIT",
    )
    _authority_identity(
        inventory["execution_source_tree"], _EXECUTION_SOURCE_TREE,
        "EXECUTION_SOURCE_TREE",
    )
    command = _exact_string(inventory["command"], "COMMAND")
    if command != _COMMAND:
        raise CountProvenanceError("COMMAND_MISMATCH")
    command_sha = _hex(inventory["command_sha256"], _HEX64, "COMMAND_SHA256")
    if command_sha != hashlib.sha256(command.encode("utf-8")).hexdigest():
        raise CountProvenanceError("COMMAND_IDENTITY_MISMATCH")
    if _exact_string(inventory["command_target_path"], "COMMAND_TARGET_PATH") != _COMMAND_TARGET_PATH:
        raise CountProvenanceError("COMMAND_TARGET_PATH_MISMATCH")
    _authority_identity(
        inventory["command_target_git_tree_sha1"], _COMMAND_TARGET_GIT_TREE_SHA1,
        "COMMAND_TARGET_GIT_TREE_SHA1",
    )
    files = inventory["files"]
    if type(files) is not list or not files or len(files) > 256:
        raise CountProvenanceError("INVENTORY_FILE_SET_MISMATCH")
    prior_path: bytes | None = None
    tree_payload = bytearray()
    seen_definitions: set[str] = set()
    count = 0
    for item in files:
        if type(item) is not dict or frozenset(item) != _INVENTORY_FILE_KEYS:
            raise CountProvenanceError("INVENTORY_FILE_OBJECT_MISMATCH")
        path = _exact_string(item["path"], "INVENTORY_FILE_PATH")
        path_raw = path.encode("utf-8")
        if _TEST_FILE.fullmatch(path) is None or (prior_path is not None and path_raw <= prior_path):
            raise CountProvenanceError("INVENTORY_FILE_ORDER_MISMATCH")
        prior_path = path_raw
        if _exact_string(item["mode"], "INVENTORY_FILE_MODE") != "100644":
            raise CountProvenanceError("INVENTORY_FILE_MODE_MISMATCH")
        blob = _hex(item["git_blob_sha1"], _HEX40, "INVENTORY_FILE_GIT_BLOB_SHA1")
        definitions = item["test_definitions"]
        if type(definitions) is not list or not definitions or len(definitions) > MAX_COUNT:
            raise CountProvenanceError("INVENTORY_TEST_SET_MISMATCH")
        prior_definition: bytes | None = None
        for definition in definitions:
            name = _exact_string(definition, "INVENTORY_TEST_DEFINITION")
            name_raw = name.encode("utf-8")
            if name in seen_definitions:
                raise CountProvenanceError("INVENTORY_TEST_DUPLICATE")
            if (
                _TEST_DEFINITION.fullmatch(name) is None
                or (prior_definition is not None and name_raw <= prior_definition)
            ):
                raise CountProvenanceError("INVENTORY_TEST_ORDER_MISMATCH")
            seen_definitions.add(name)
            prior_definition = name_raw
            count += 1
            if count > MAX_COUNT:
                raise CountProvenanceError("INVENTORY_TEST_COUNT_OUT_OF_RANGE")
        tree_payload.extend(b"100644 " + path_raw + b"\0" + bytes.fromhex(blob))
    tree_sha = hashlib.sha1(
        b"tree " + str(len(tree_payload)).encode("ascii") + b"\0" + bytes(tree_payload)
    ).hexdigest()
    if tree_sha != _COMMAND_TARGET_GIT_TREE_SHA1:
        raise CountProvenanceError("INVENTORY_TREE_IDENTITY_MISMATCH")
    canonical = (json.dumps(inventory, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    if canonical != inventory_raw:
        raise CountProvenanceError("INVENTORY_CANONICAL_FRAMING_MISMATCH")
    if (
        len(inventory_raw) != _INVENTORY_BYTES
        or hashlib.sha256(inventory_raw).hexdigest() != _INVENTORY_SHA256
        or git_blob_sha1(inventory_raw) != _INVENTORY_GIT_BLOB_SHA1
    ):
        raise CountProvenanceError("INVENTORY_AUTHORITY_MISMATCH")
    return count


def _validate_gate_receipt(receipt_raw: bytes, log_raw: bytes, inventory_count: int) -> dict:
    _preflight_bytes(receipt_raw, "GATE_RECEIPT")
    _preflight_bytes(log_raw, "LOG")
    receipt = _json_object(receipt_raw, _GATE_KEYS, "project-om.repository-gate-receipt.v18")
    head = _authority_identity(receipt["candidate_head"], _CANDIDATE_HEAD, "CANDIDATE_HEAD")
    tree = _authority_identity(receipt["candidate_tree"], _CANDIDATE_TREE, "CANDIDATE_TREE")
    _authority_identity(
        receipt["execution_source_commit"], _EXECUTION_SOURCE_COMMIT,
        "EXECUTION_SOURCE_COMMIT",
    )
    inventory_path = _exact_string(receipt["inventory_path"], "INVENTORY_PATH")
    if inventory_path != _INVENTORY_PATH:
        raise CountProvenanceError("INVENTORY_PATH_MISMATCH")
    if (
        _exact_int(receipt["inventory_bytes"], "INVENTORY_BYTES", MAX_DOCUMENT_BYTES)
        != _INVENTORY_BYTES
        or _hex(receipt["inventory_sha256"], _HEX64, "INVENTORY_SHA256")
        != _INVENTORY_SHA256
        or _hex(receipt["inventory_git_blob_sha1"], _HEX40, "INVENTORY_GIT_BLOB_SHA1")
        != _INVENTORY_GIT_BLOB_SHA1
    ):
        raise CountProvenanceError("INVENTORY_LINKAGE_MISMATCH")
    _authority_identity(
        receipt["execution_source_tree"], _EXECUTION_SOURCE_TREE,
        "EXECUTION_SOURCE_TREE",
    )
    run_id = _exact_string(receipt["run_id"], "RUN_ID")
    if _RUN.fullmatch(run_id) is None:
        raise CountProvenanceError("RUN_ID_MISMATCH")
    command = _exact_string(receipt["command"], "COMMAND")
    if command != _COMMAND:
        raise CountProvenanceError("COMMAND_MISMATCH")
    command_sha = _hex(receipt["command_sha256"], _HEX64, "COMMAND_SHA256")
    if command_sha != hashlib.sha256(command.encode("utf-8")).hexdigest():
        raise CountProvenanceError("COMMAND_IDENTITY_MISMATCH")
    target_path = _exact_string(receipt["command_target_path"], "COMMAND_TARGET_PATH")
    if target_path != _COMMAND_TARGET_PATH:
        raise CountProvenanceError("COMMAND_TARGET_PATH_MISMATCH")
    _authority_identity(
        receipt["command_target_git_tree_sha1"], _COMMAND_TARGET_GIT_TREE_SHA1,
        "COMMAND_TARGET_GIT_TREE_SHA1",
    )
    path = _exact_string(receipt["log_path"], "LOG_PATH")
    if path != _LOG_PATH.format(run=run_id[-1]):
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
    if exit_code != 0 or declared != parsed or passed != parsed or parsed != inventory_count:
        raise CountProvenanceError("GATE_RECEIPT_COUNT_MISMATCH")
    return {"candidate_head": head, "candidate_tree": tree, "run_id": run_id, "count": parsed}


def validate_gate_receipt(receipt_raw: bytes, log_raw: bytes, inventory_raw: bytes) -> dict:
    _preflight_bytes(receipt_raw, "GATE_RECEIPT")
    _preflight_bytes(log_raw, "LOG")
    _preflight_bytes(inventory_raw, "INVENTORY")
    return _validate_gate_receipt(receipt_raw, log_raw, _inventory_count(inventory_raw))


def _preflight_gate_pairs(gate_pairs: object) -> list[tuple[bytes, bytes]]:
    if type(gate_pairs) is not list or len(gate_pairs) != 2:
        raise CountProvenanceError("GATE_PAIR_SET_MISMATCH")
    for pair in gate_pairs:
        if type(pair) is not tuple:
            raise CountProvenanceError("GATE_PAIR_TUPLE_REQUIRED")
        if len(pair) != 2:
            raise CountProvenanceError("GATE_PAIR_CARDINALITY_MISMATCH")
        if type(pair[0]) is not bytes:
            raise CountProvenanceError("GATE_RECEIPT_BYTES_REQUIRED")
        if type(pair[1]) is not bytes:
            raise CountProvenanceError("LOG_BYTES_REQUIRED")
        _preflight_bytes(pair[0], "GATE_RECEIPT")
        _preflight_bytes(pair[1], "LOG")
    return gate_pairs


def derive_accounting(
    component_raw: bytes,
    source_receipt_raw: bytes,
    inventory_raw: bytes,
    gate_pairs: list[tuple[bytes, bytes]],
) -> dict:
    _preflight_bytes(component_raw, "COMPONENT_RECEIPT")
    _preflight_bytes(source_receipt_raw, "SOURCE_RECEIPT")
    _preflight_bytes(inventory_raw, "INVENTORY")
    pairs = _preflight_gate_pairs(gate_pairs)
    inventory_count = _inventory_count(inventory_raw)
    component = _json_object(
        component_raw, _COMPONENT_KEYS, "project-om.retained-components-receipt.v18"
    )
    head = _authority_identity(component["candidate_head"], _CANDIDATE_HEAD, "CANDIDATE_HEAD")
    tree = _authority_identity(component["candidate_tree"], _CANDIDATE_TREE, "CANDIDATE_TREE")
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
    validated = [
        _validate_gate_receipt(pairs[index][0], pairs[index][1], inventory_count)
        for index in range(2)
    ]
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
