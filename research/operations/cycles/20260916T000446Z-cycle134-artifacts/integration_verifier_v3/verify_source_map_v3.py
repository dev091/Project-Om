from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import shutil
import signal
import stat
import subprocess
import sys
import threading
import unicodedata
from dataclasses import dataclass
from typing import Any


HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SOURCE_MAP = ROOT / (
    "research/operations/cycles/20260915T220753Z-cycle132-artifacts/"
    "integration_candidate/source-map.json"
)
AUTHORITY = HERE / "source-map-authority.json"
AUTHORITY_GIT_BLOB_SHA1 = "376da4b8f804f649b7a167fc2732d0484f5a3e45"
GIT_CANDIDATES = ("/usr/bin/git", "/usr/local/bin/git")
GIT_TIMEOUT_SECONDS = 10.0
IO_CHUNK = 65_536
MAX_GIT_STDERR = 16_384
MAX_ENTRY_BYTES = 1_048_576
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
MODE = re.compile(r"100(?:644|755)\Z")
SOURCE_NAMES = ("pr3", "pr48", "pr60")


class VerificationError(Exception):
    """Typed fail-closed verifier error safe for CLI reporting."""


@dataclass(frozen=True)
class VerifiedEntry:
    path: str
    mode: str
    blob: str
    size: int


def _fail(code: str) -> None:
    raise VerificationError(code)


def _exact_dict(value: object, keys: set[str], code: str) -> dict[str, Any]:
    if type(value) is not dict:
        _fail(f"{code}_TYPE")
    if set(value) != keys:
        _fail(f"{code}_SCHEMA")
    return value


def _exact_list(value: object, code: str) -> list[Any]:
    if type(value) is not list:
        _fail(f"{code}_TYPE")
    return value


def _exact_str(value: object, code: str) -> str:
    if type(value) is not str:
        _fail(f"{code}_TYPE")
    return value


def _exact_int(value: object, code: str) -> int:
    if type(value) is not int:
        _fail(f"{code}_TYPE")
    return value


def _hex(value: object, pattern: re.Pattern[str], code: str) -> str:
    text = _exact_str(value, code)
    if pattern.fullmatch(text) is None:
        _fail(f"{code}_FORMAT")
    return text


def _git_blob(raw: bytes) -> str:
    return hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
    ).hexdigest()


def _safe_path(value: object, code: str) -> str:
    path = _exact_str(value, code)
    if not path or len(path.encode("utf-8")) > 4096:
        _fail(f"{code}_LENGTH")
    if path.startswith(("/", "\\")) or "\\" in path or "\x00" in path:
        _fail(f"{code}_ABSOLUTE_OR_SEPARATOR")
    if len(path) >= 2 and path[0].isalpha() and path[1] == ":":
        _fail(f"{code}_DRIVE")
    parts = path.split("/")
    if any(part in ("", ".", "..") for part in parts):
        _fail(f"{code}_SEGMENT")
    if any(unicodedata.category(char) == "Cf" for char in path):
        _fail(f"{code}_FORMAT_CONTROL")
    return path


def _load_json(raw: bytes, code: str) -> dict[str, Any]:
    if type(raw) is not bytes:
        _fail(f"{code}_BYTES_TYPE")
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise VerificationError(f"{code}_JSON") from exc
    if type(value) is not dict:
        _fail(f"{code}_TYPE")
    return value


def validate_authority(raw: bytes, *, check_identity: bool = True) -> dict[str, Any]:
    authority = _exact_dict(
        _load_json(raw, "AUTHORITY"),
        {
            "schema",
            "repository",
            "authority_commit",
            "authority_tree",
            "source_map_path",
            "source_map_git_blob_sha1",
            "source_map_sha256",
            "source_map_bytes",
            "git_executable",
            "file_count",
            "selected_counts",
            "sources",
            "gate_boundaries",
        },
        "AUTHORITY",
    )
    if authority["schema"] != "project-om.cycle134.integration-source-map-authority.v3":
        _fail("AUTHORITY_SCHEMA_VALUE")
    if authority["repository"] != "dev091/Project-Om":
        _fail("AUTHORITY_REPOSITORY")
    _hex(authority["authority_commit"], HEX40, "AUTHORITY_COMMIT")
    _hex(authority["authority_tree"], HEX40, "AUTHORITY_TREE")
    _safe_path(authority["source_map_path"], "AUTHORITY_SOURCE_MAP_PATH")
    _hex(authority["source_map_git_blob_sha1"], HEX40, "AUTHORITY_MAP_BLOB")
    _hex(authority["source_map_sha256"], HEX64, "AUTHORITY_MAP_SHA256")
    if not 0 < _exact_int(authority["source_map_bytes"], "AUTHORITY_MAP_BYTES") <= MAX_ENTRY_BYTES:
        _fail("AUTHORITY_MAP_BYTES_RANGE")
    executable = _exact_dict(
        authority["git_executable"],
        {"basename", "sha256", "bytes", "version"},
        "AUTHORITY_GIT_EXECUTABLE",
    )
    if _exact_str(executable["basename"], "AUTHORITY_GIT_BASENAME") != "git":
        _fail("AUTHORITY_GIT_BASENAME_VALUE")
    _hex(executable["sha256"], HEX64, "AUTHORITY_GIT_SHA256")
    if not 0 < _exact_int(executable["bytes"], "AUTHORITY_GIT_BYTES") <= 64 * 1024 * 1024:
        _fail("AUTHORITY_GIT_BYTES_RANGE")
    version = _exact_str(executable["version"], "AUTHORITY_GIT_VERSION")
    if not version.startswith("git version ") or len(version) > 128:
        _fail("AUTHORITY_GIT_VERSION_VALUE")
    if _exact_int(authority["file_count"], "AUTHORITY_FILE_COUNT") != 233:
        _fail("AUTHORITY_FILE_COUNT_VALUE")
    counts = _exact_dict(authority["selected_counts"], set(SOURCE_NAMES), "AUTHORITY_COUNTS")
    for name in SOURCE_NAMES:
        if _exact_int(counts[name], f"AUTHORITY_COUNT_{name}") < 0:
            _fail("AUTHORITY_COUNT_RANGE")
    if sum(counts.values()) != authority["file_count"]:
        _fail("AUTHORITY_COUNT_SUM")
    sources = _exact_dict(authority["sources"], set(SOURCE_NAMES), "AUTHORITY_SOURCES")
    for name in SOURCE_NAMES:
        source = _exact_dict(sources[name], {"commit", "tree"}, f"AUTHORITY_SOURCE_{name}")
        _hex(source["commit"], HEX40, f"AUTHORITY_SOURCE_{name}_COMMIT")
        _hex(source["tree"], HEX40, f"AUTHORITY_SOURCE_{name}_TREE")
    boundaries = _exact_dict(
        authority["gate_boundaries"],
        {
            "phase1",
            "authenticated_external_bodies",
            "promotions",
            "scientific_or_physical_certification",
        },
        "AUTHORITY_BOUNDARIES",
    )
    if boundaries != {
        "phase1": "IN_PROGRESS",
        "authenticated_external_bodies": "0/4",
        "promotions": 0,
        "scientific_or_physical_certification": False,
    }:
        _fail("AUTHORITY_BOUNDARIES_VALUE")
    if check_identity and _git_blob(raw) != AUTHORITY_GIT_BLOB_SHA1:
        _fail("AUTHORITY_IDENTITY")
    return authority


def validate_source_map(
    raw: bytes, authority: dict[str, Any], *, check_identity: bool = True
) -> dict[str, Any]:
    document = _exact_dict(
        _load_json(raw, "SOURCE_MAP"),
        {
            "schema",
            "repository",
            "cycle_id",
            "task_id",
            "base",
            "reviewed_inputs",
            "selection_precedence",
            "file_count",
            "selected_counts",
            "entries",
            "gate_boundaries",
        },
        "SOURCE_MAP",
    )
    for key in ("schema", "repository", "cycle_id", "task_id"):
        _exact_str(document[key], f"SOURCE_MAP_{key.upper()}")
    if document["schema"] != "project-om.cycle132.integration-source-map.v1":
        _fail("SOURCE_MAP_SCHEMA_VALUE")
    if document["repository"] != authority["repository"]:
        _fail("SOURCE_MAP_REPOSITORY")
    base = _exact_dict(
        document["base"],
        {
            "main_commit", "main_tree", "pr1_commit", "pr1_tree",
            "pr2_commit", "pr2_tree", "pr3_commit", "pr3_tree",
        },
        "SOURCE_MAP_BASE",
    )
    for key, value in base.items():
        _hex(value, HEX40, f"SOURCE_MAP_BASE_{key.upper()}")
    reviewed = _exact_dict(document["reviewed_inputs"], {"pr48", "pr60"}, "SOURCE_MAP_REVIEWED")
    for name in ("pr48", "pr60"):
        item_keys = {"commit", "tree", "selection"}
        if name == "pr60":
            item_keys.add("manifest_blob")
        item = _exact_dict(reviewed[name], item_keys, f"SOURCE_MAP_REVIEWED_{name}")
        _hex(item["commit"], HEX40, f"SOURCE_MAP_REVIEWED_{name}_COMMIT")
        _hex(item["tree"], HEX40, f"SOURCE_MAP_REVIEWED_{name}_TREE")
        _exact_str(item["selection"], f"SOURCE_MAP_REVIEWED_{name}_SELECTION")
        if name == "pr60":
            _hex(item["manifest_blob"], HEX40, "SOURCE_MAP_REVIEWED_PR60_MANIFEST")
    precedence = _exact_list(document["selection_precedence"], "SOURCE_MAP_PRECEDENCE")
    if len(precedence) != 3 or any(type(value) is not str for value in precedence):
        _fail("SOURCE_MAP_PRECEDENCE_VALUE")
    boundaries = _exact_dict(
        document["gate_boundaries"],
        {"phase1", "external_bodies_authenticated", "promotions", "scientific_or_physical_certification"},
        "SOURCE_MAP_BOUNDARIES",
    )
    if boundaries != {
        "phase1": "IN_PROGRESS",
        "external_bodies_authenticated": "0/4",
        "promotions": 0,
        "scientific_or_physical_certification": False,
    }:
        _fail("SOURCE_MAP_BOUNDARIES_VALUE")
    count = _exact_int(document["file_count"], "SOURCE_MAP_FILE_COUNT")
    if count != authority["file_count"]:
        _fail("SOURCE_MAP_FILE_COUNT_VALUE")
    counts = _exact_dict(document["selected_counts"], set(SOURCE_NAMES), "SOURCE_MAP_COUNTS")
    for name in SOURCE_NAMES:
        _exact_int(counts[name], f"SOURCE_MAP_COUNT_{name}")
    if counts != authority["selected_counts"]:
        _fail("SOURCE_MAP_COUNTS_VALUE")
    entries = _exact_list(document["entries"], "SOURCE_MAP_ENTRIES")
    if len(entries) != count:
        _fail("SOURCE_MAP_ENTRY_COUNT")

    seen: set[str] = set()
    derived = {name: 0 for name in SOURCE_NAMES}
    previous: bytes | None = None
    for index, raw_entry in enumerate(entries):
        entry = _exact_dict(
            raw_entry,
            {
                "path", "mode", "bytes", "git_blob_sha1", "sha256",
                "selected_source", "selected_commit", "selected_tree", "identical_in",
            },
            f"ENTRY_{index}",
        )
        path = _safe_path(entry["path"], f"ENTRY_{index}_PATH")
        encoded = path.encode("utf-8")
        if previous is not None and encoded <= previous:
            _fail("ENTRY_ORDER_OR_DUPLICATE")
        previous = encoded
        if path in seen:
            _fail("ENTRY_DUPLICATE")
        seen.add(path)
        mode = _exact_str(entry["mode"], f"ENTRY_{index}_MODE")
        if MODE.fullmatch(mode) is None:
            _fail(f"ENTRY_{index}_MODE_VALUE")
        size = _exact_int(entry["bytes"], f"ENTRY_{index}_BYTES")
        if not 0 <= size <= MAX_ENTRY_BYTES:
            _fail(f"ENTRY_{index}_BYTES_RANGE")
        _hex(entry["git_blob_sha1"], HEX40, f"ENTRY_{index}_BLOB")
        _hex(entry["sha256"], HEX64, f"ENTRY_{index}_SHA256")
        source_name = _exact_str(entry["selected_source"], f"ENTRY_{index}_SOURCE")
        if source_name not in SOURCE_NAMES:
            _fail(f"ENTRY_{index}_SOURCE_VALUE")
        source = authority["sources"][source_name]
        if entry["selected_commit"] != source["commit"]:
            _fail(f"ENTRY_{index}_COMMIT_VALUE")
        if entry["selected_tree"] != source["tree"]:
            _fail(f"ENTRY_{index}_TREE_VALUE")
        identical = _exact_list(entry["identical_in"], f"ENTRY_{index}_IDENTICAL")
        if not identical or any(type(name) is not str or name not in SOURCE_NAMES for name in identical):
            _fail(f"ENTRY_{index}_IDENTICAL_VALUE")
        if len(identical) != len(set(identical)):
            _fail(f"ENTRY_{index}_IDENTICAL_DUPLICATE")
        derived[source_name] += 1
    if derived != counts:
        _fail("SOURCE_MAP_DERIVED_COUNTS")
    if check_identity:
        _authenticate_inputs(raw, authority)
    return document


def _authenticate_inputs(source_map_raw: bytes, authority: dict[str, Any]) -> None:
    if len(source_map_raw) != authority["source_map_bytes"]:
        _fail("SOURCE_MAP_BYTES")
    if _git_blob(source_map_raw) != authority["source_map_git_blob_sha1"]:
        _fail("SOURCE_MAP_BLOB_IDENTITY")
    if hashlib.sha256(source_map_raw).hexdigest() != authority["source_map_sha256"]:
        _fail("SOURCE_MAP_SHA256_IDENTITY")


def _prevalidate_root_and_paths(root: object, document: dict[str, Any]) -> pathlib.Path:
    """Reject type/path/symlink states before Git, file reads, or hashing."""
    if type(root) is not pathlib.PosixPath and type(root) is not pathlib.WindowsPath:
        _fail("ROOT_TYPE")
    raw_root = os.fspath(root)
    if type(raw_root) is not str or not raw_root or "\x00" in raw_root:
        _fail("ROOT_PATH_VALUE")
    try:
        root_stat = os.lstat(raw_root)
    except OSError as exc:
        raise VerificationError("ROOT_LSTAT") from exc
    if stat.S_ISLNK(root_stat.st_mode) or not stat.S_ISDIR(root_stat.st_mode):
        _fail("ROOT_SYMLINK_OR_TYPE")
    root_real = pathlib.Path(raw_root).resolve(strict=True)
    for index, entry in enumerate(document["entries"]):
        path = _safe_path(entry["path"], f"ENTRY_{index}_PATH")
        current = root_real
        parts = pathlib.PurePosixPath(path).parts
        for part_index, part in enumerate(parts):
            current = current / part
            try:
                observed = os.lstat(current)
            except OSError as exc:
                raise VerificationError(f"LOCAL_PATH_LSTAT_{index}_{part_index}") from exc
            if stat.S_ISLNK(observed.st_mode):
                _fail("LOCAL_PATH_SYMLINK")
            if part_index < len(parts) - 1 and not stat.S_ISDIR(observed.st_mode):
                _fail("LOCAL_PATH_PARENT_TYPE")
        if not stat.S_ISREG(observed.st_mode):
            _fail("LOCAL_PATH_FILE_TYPE")
        if observed.st_size != entry["bytes"]:
            _fail("LOCAL_PATH_SIZE")
    return root_real


def _select_git(authority: dict[str, Any]) -> pathlib.Path:
    expected = authority["git_executable"]
    candidates: list[str] = list(GIT_CANDIDATES)
    discovered = shutil.which("git")
    if discovered and discovered not in candidates:
        candidates.append(discovered)
    for raw_path in candidates:
        if type(raw_path) is not str or not raw_path.startswith("/") or "\x00" in raw_path:
            continue
        try:
            observed = os.lstat(raw_path)
        except OSError:
            continue
        if stat.S_ISLNK(observed.st_mode) or not stat.S_ISREG(observed.st_mode):
            continue
        if observed.st_size != expected["bytes"]:
            continue
        path = pathlib.Path(raw_path)
        try:
            raw = path.read_bytes()
        except OSError:
            continue
        if type(raw) is bytes and hashlib.sha256(raw).hexdigest() == expected["sha256"]:
            return path
    _fail("GIT_EXECUTABLE_IDENTITY")


class GitReader:
    def __init__(self, root: pathlib.Path, executable: pathlib.Path):
        if type(root) is not pathlib.PosixPath and type(root) is not pathlib.WindowsPath:
            _fail("GIT_ROOT_TYPE")
        if type(executable) is not pathlib.PosixPath and type(executable) is not pathlib.WindowsPath:
            _fail("GIT_EXECUTABLE_TYPE")
        self.root = root
        self.executable = executable

    @staticmethod
    def _drain(stream: Any, limit: int, sink: bytearray, overflow: list[bool]) -> None:
        try:
            while True:
                chunk = stream.read(IO_CHUNK)
                if not chunk:
                    break
                remaining = limit + 1 - len(sink)
                if remaining > 0:
                    sink.extend(chunk[:remaining])
                if len(chunk) > remaining or len(sink) > limit:
                    overflow[0] = True
        finally:
            stream.close()

    @staticmethod
    def _terminate(process: subprocess.Popen[bytes]) -> None:
        try:
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
        except (OSError, ProcessLookupError):
            pass

    def _run(self, args: list[str], limit: int) -> bytes:
        if type(args) is not list or any(type(value) is not str for value in args):
            _fail("GIT_ARGS_TYPE")
        if type(limit) is not int or not 0 <= limit <= MAX_ENTRY_BYTES + 4096:
            _fail("GIT_LIMIT_TYPE_OR_RANGE")
        process = subprocess.Popen(
            [os.fspath(self.executable), "-C", os.fspath(self.root), *args],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=(os.name == "posix"),
        )
        if process.stdout is None or process.stderr is None:
            self._terminate(process)
            _fail("GIT_PIPE_SETUP")
        stdout = bytearray()
        stderr = bytearray()
        stdout_overflow = [False]
        stderr_overflow = [False]
        threads = (
            threading.Thread(target=self._drain, args=(process.stdout, limit, stdout, stdout_overflow), daemon=True),
            threading.Thread(target=self._drain, args=(process.stderr, MAX_GIT_STDERR, stderr, stderr_overflow), daemon=True),
        )
        for thread in threads:
            thread.start()
        try:
            returncode = process.wait(timeout=GIT_TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired as exc:
            self._terminate(process)
            process.wait(timeout=2)
            raise VerificationError("GIT_TIMEOUT") from exc
        finally:
            for thread in threads:
                thread.join(timeout=2)
            if any(thread.is_alive() for thread in threads):
                self._terminate(process)
                _fail("GIT_DRAIN_TIMEOUT")
        if stdout_overflow[0]:
            _fail("GIT_STDOUT_LIMIT")
        if stderr_overflow[0]:
            _fail("GIT_STDERR_LIMIT")
        if returncode != 0:
            _fail("GIT_COMMAND_FAILED")
        return bytes(stdout)

    def tree(self, commit: str) -> str:
        raw = self._run(["rev-parse", f"{commit}^{{tree}}"], 41)
        text = raw.decode("ascii", "strict").strip()
        if HEX40.fullmatch(text) is None:
            _fail("GIT_TREE_FORMAT")
        return text

    def entry(self, commit: str, path: str, expected_size: int) -> tuple[VerifiedEntry, bytes]:
        raw = self._run(["ls-tree", "-z", commit, "--", path], 4096)
        if not raw.endswith(b"\0") or raw.count(b"\0") != 1:
            _fail("GIT_LS_TREE_CARDINALITY")
        header, observed_path = raw[:-1].split(b"\t", 1)
        try:
            mode, kind, blob = header.decode("ascii").split(" ")
            decoded_path = observed_path.decode("utf-8")
        except (UnicodeDecodeError, ValueError) as exc:
            raise VerificationError("GIT_LS_TREE_FORMAT") from exc
        if kind != "blob" or decoded_path != path or MODE.fullmatch(mode) is None or HEX40.fullmatch(blob) is None:
            _fail("GIT_LS_TREE_VALUE")
        body = self._run(["cat-file", "blob", blob], expected_size)
        return VerifiedEntry(path=path, mode=mode, blob=blob, size=len(body)), body


def verify_repository(
    document: dict[str, Any], authority: dict[str, Any], root: pathlib.Path
) -> dict[str, int]:
    root_real = _prevalidate_root_and_paths(root, document)
    repository = GitReader(root_real, _select_git(authority))
    sources: dict[str, tuple[str, str]] = {}
    for entry in document["entries"]:
        sources[entry["selected_source"]] = (entry["selected_commit"], entry["selected_tree"])
    for name in SOURCE_NAMES:
        commit, expected_tree = sources[name]
        if repository.tree(commit) != expected_tree:
            _fail(f"SOURCE_TREE_MISMATCH_{name}")

    checked = 0
    for entry in document["entries"]:
        verified, source_bytes = repository.entry(entry["selected_commit"], entry["path"], entry["bytes"])
        if verified.mode != entry["mode"] or verified.blob != entry["git_blob_sha1"] or verified.size != entry["bytes"]:
            _fail("SOURCE_ENTRY_IDENTITY")
        if hashlib.sha256(source_bytes).hexdigest() != entry["sha256"]:
            _fail("SOURCE_ENTRY_SHA256")
        local = root_real.joinpath(*pathlib.PurePosixPath(entry["path"]).parts)
        local_bytes = local.read_bytes()
        if type(local_bytes) is not bytes:
            _fail("LOCAL_SOURCE_BYTES_TYPE")
        if local_bytes != source_bytes:
            _fail("LOCAL_SOURCE_MISMATCH")
        checked += 1
    return {"entries": checked, "sources": len(sources)}


def verify(source_map_raw: bytes, authority_raw: bytes, root: pathlib.Path) -> dict[str, int]:
    if type(source_map_raw) is not bytes:
        _fail("SOURCE_MAP_BYTES_TYPE")
    if type(authority_raw) is not bytes:
        _fail("AUTHORITY_BYTES_TYPE")
    # Parse and close schemas first without hashing or touching repository objects.
    # Local root/path/symlink confinement is then established before any hash,
    # file-content read, or Git subprocess operation.
    authority = validate_authority(authority_raw, check_identity=False)
    document = validate_source_map(source_map_raw, authority, check_identity=False)
    _prevalidate_root_and_paths(root, document)
    if _git_blob(authority_raw) != AUTHORITY_GIT_BLOB_SHA1:
        _fail("AUTHORITY_IDENTITY")
    _authenticate_inputs(source_map_raw, authority)
    return verify_repository(document, authority, root)


def main() -> int:
    try:
        result = verify(SOURCE_MAP.read_bytes(), AUTHORITY.read_bytes(), ROOT)
    except (OSError, VerificationError, subprocess.SubprocessError) as exc:
        code = exc.args[0] if isinstance(exc, VerificationError) and exc.args else type(exc).__name__
        print(f"REJECT {code}")
        return 1
    print(f"PASS repository-backed source map entries={result['entries']} sources={result['sources']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
