from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import re
import signal
import stat
import subprocess
import threading
import unicodedata
from dataclasses import dataclass
from typing import Any


SCHEMA = "project-om-cycle-artifact-manifest-v3"
REPOSITORY = "dev091/Project-Om"
REJECTED_PARENT_COMMIT = "15fbaf8551b5fadcff86d41186d788e69e26066a"
REJECTED_PARENT_TREE = "65e8c40466cd7baa83c9329de8c10932d6836adc"
ROOT_ALGORITHM = (
    "sha256(concat(compact lexical-key JSON payload lines, each one-byte "
    "LF-terminated, sorted by UTF-8 path bytes))"
)
PAYLOAD_PREFIX = (
    "research/operations/cycles/20260916T020623Z-cycle136-artifacts/"
    "integration_verifier_v5/"
)
MANIFEST_PATH = PAYLOAD_PREFIX + "artifact-manifest.json"
GIT_EXECUTABLE = pathlib.Path("/usr/bin/git")
GIT_BYTES = 4_066_232
GIT_SHA256 = "2a8c18fbf43da9f692d75474c72bea9dfd796c260b0f3dfe456376abc3bbd668"
MAX_STDERR = 16_384
MAX_STDOUT = 1_048_576
IO_CHUNK = 65_536
TIMEOUT_SECONDS = 10.0
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")


class ManifestError(ValueError):
    """Typed fail-closed publication verification error."""


@dataclass(frozen=True)
class GitEntry:
    mode: str
    kind: str
    blob: str
    path: str


def _fail(code: str) -> None:
    raise ManifestError(code)


def _exact_dict(value: object, keys: set[str], code: str) -> dict[str, Any]:
    if type(value) is not dict:
        _fail(code + "_TYPE")
    if set(value) != keys:
        _fail(code + "_SCHEMA")
    return value


def _exact_list(value: object, code: str) -> list[Any]:
    if type(value) is not list:
        _fail(code + "_TYPE")
    return value


def _exact_str(value: object, code: str) -> str:
    if type(value) is not str:
        _fail(code + "_TYPE")
    return value


def _exact_int(value: object, code: str) -> int:
    if type(value) is not int:
        _fail(code + "_TYPE")
    return value


def _exact_bool(value: object, code: str) -> bool:
    if type(value) is not bool:
        _fail(code + "_TYPE")
    return value


def _hex(value: object, pattern: re.Pattern[str], code: str) -> str:
    text = _exact_str(value, code)
    if pattern.fullmatch(text) is None:
        _fail(code + "_FORMAT")
    return text


def _safe_path(value: object, code: str) -> str:
    path = _exact_str(value, code)
    if not path or len(path.encode("utf-8")) > 4096:
        _fail(code + "_LENGTH")
    if path.startswith(("/", "\\")) or "\\" in path or "\x00" in path:
        _fail(code + "_ABSOLUTE_OR_SEPARATOR")
    if len(path) >= 2 and path[0].isalpha() and path[1] == ":":
        _fail(code + "_DRIVE")
    parts = path.split("/")
    if any(part in ("", ".", "..") for part in parts):
        _fail(code + "_SEGMENT")
    if any(unicodedata.category(char) == "Cf" for char in path):
        _fail(code + "_FORMAT_CONTROL")
    return path


def _reject_constant(_: str) -> object:
    _fail("MANIFEST_NONFINITE")


def _reject_duplicate(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if type(key) is not str:
            _fail("MANIFEST_KEY_TYPE")
        if key in result:
            _fail("MANIFEST_DUPLICATE_KEY")
        result[key] = value
    return result


def parse_manifest(raw: object) -> dict[str, Any]:
    if type(raw) is not bytes:
        _fail("MANIFEST_BYTES_TYPE")
    if not raw.endswith(b"\n") or raw.endswith(b"\n\n"):
        _fail("MANIFEST_FRAMING")
    if raw[:-1].endswith((b" ", b"\t", b"\r", b"\n")):
        _fail("MANIFEST_FRAMING")
    if raw.startswith((b" ", b"\t", b"\r", b"\n")):
        _fail("MANIFEST_FRAMING")
    try:
        text = raw[:-1].decode("utf-8")
        value = json.loads(
            text,
            object_pairs_hook=_reject_duplicate,
            parse_constant=_reject_constant,
        )
    except ManifestError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ManifestError("MANIFEST_JSON") from exc
    return _exact_dict(
        value,
        {
            "schema_version",
            "repository",
            "cycle_id",
            "task_id",
            "run_id",
            "branch",
            "rejected_parent_commit",
            "rejected_parent_tree",
            "payload_commit",
            "payload_tree",
            "manifest_published_last",
            "root_algorithm",
            "payload_count",
            "payload_preimage_bytes",
            "payload_root_sha256",
            "payloads",
            "gate_boundaries",
            "verdict",
        },
        "MANIFEST",
    )


def validate_document(document: dict[str, Any]) -> list[dict[str, Any]]:
    expected_strings = {
        "schema_version": SCHEMA,
        "repository": REPOSITORY,
        "cycle_id": "20260916T020623Z-cycle136",
        "task_id": "phase1-integration-repository-manifest-verifier-v5-cycle136-1",
        "run_id": "/root/cycle136_verifier_v5",
        "branch": "integration/phase1-pr64-verifier-v5-cycle136",
        "rejected_parent_commit": REJECTED_PARENT_COMMIT,
        "rejected_parent_tree": REJECTED_PARENT_TREE,
        "root_algorithm": ROOT_ALGORITHM,
        "verdict": "PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEWS",
    }
    for key, expected in expected_strings.items():
        if _exact_str(document[key], "MANIFEST_" + key.upper()) != expected:
            _fail("MANIFEST_" + key.upper() + "_VALUE")
    _hex(document["payload_commit"], HEX40, "MANIFEST_PAYLOAD_COMMIT")
    _hex(document["payload_tree"], HEX40, "MANIFEST_PAYLOAD_TREE")
    if not _exact_bool(document["manifest_published_last"], "MANIFEST_PUBLISHED_LAST"):
        _fail("MANIFEST_PUBLISHED_LAST_VALUE")
    boundaries = _exact_dict(
        document["gate_boundaries"],
        {
            "phase1",
            "authenticated_external_bodies",
            "promotions",
            "merged",
            "scientific_or_physical_certification",
        },
        "MANIFEST_GATE_BOUNDARIES",
    )
    if (
        _exact_str(boundaries["phase1"], "GATE_PHASE1") != "IN_PROGRESS"
        or _exact_str(boundaries["authenticated_external_bodies"], "GATE_BODIES") != "0/4"
        or _exact_int(boundaries["promotions"], "GATE_PROMOTIONS") != 0
        or _exact_bool(boundaries["merged"], "GATE_MERGED")
        or _exact_bool(boundaries["scientific_or_physical_certification"], "GATE_CERTIFICATION")
    ):
        _fail("MANIFEST_GATE_BOUNDARIES_VALUE")
    count = _exact_int(document["payload_count"], "MANIFEST_PAYLOAD_COUNT")
    preimage_bytes = _exact_int(document["payload_preimage_bytes"], "MANIFEST_PREIMAGE_BYTES")
    if count <= 0 or preimage_bytes <= 0:
        _fail("MANIFEST_COUNT_OR_BYTES_RANGE")
    _hex(document["payload_root_sha256"], HEX64, "MANIFEST_PAYLOAD_ROOT")
    payloads = _exact_list(document["payloads"], "MANIFEST_PAYLOADS")
    if len(payloads) != count:
        _fail("MANIFEST_PAYLOAD_COUNT_VALUE")
    normalized: list[dict[str, Any]] = []
    for index, value in enumerate(payloads):
        item = _exact_dict(
            value, {"path", "git_blob_sha1", "bytes", "sha256"}, f"PAYLOAD_{index}"
        )
        path = _safe_path(item["path"], f"PAYLOAD_{index}_PATH")
        if not path.startswith(PAYLOAD_PREFIX) or path.endswith("/artifact-manifest.json"):
            _fail(f"PAYLOAD_{index}_PATH_SCOPE")
        blob = _hex(item["git_blob_sha1"], HEX40, f"PAYLOAD_{index}_BLOB")
        size = _exact_int(item["bytes"], f"PAYLOAD_{index}_BYTES")
        if size < 0 or size > MAX_STDOUT:
            _fail(f"PAYLOAD_{index}_BYTES_RANGE")
        sha256 = _hex(item["sha256"], HEX64, f"PAYLOAD_{index}_SHA256")
        normalized.append(
            {"path": path, "git_blob_sha1": blob, "bytes": size, "sha256": sha256}
        )
    paths = [item["path"] for item in normalized]
    if paths != sorted(paths, key=lambda value: value.encode("utf-8")):
        _fail("MANIFEST_PAYLOAD_ORDER")
    if len(paths) != len(set(paths)):
        _fail("MANIFEST_PAYLOAD_DUPLICATE")
    return normalized


def canonical_preimage(payloads: list[dict[str, Any]]) -> bytes:
    return b"".join(
        json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        + b"\n"
        for item in payloads
    )


class RepositoryReader:
    def __init__(self, root: object):
        if type(root) not in (pathlib.PosixPath, pathlib.WindowsPath):
            _fail("ROOT_TYPE")
        try:
            observed = os.lstat(root)
        except OSError as exc:
            raise ManifestError("ROOT_LSTAT") from exc
        if stat.S_ISLNK(observed.st_mode) or not stat.S_ISDIR(observed.st_mode):
            _fail("ROOT_SYMLINK_OR_TYPE")
        git_stat = os.lstat(GIT_EXECUTABLE)
        if stat.S_ISLNK(git_stat.st_mode) or not stat.S_ISREG(git_stat.st_mode):
            _fail("GIT_EXECUTABLE_TYPE")
        if git_stat.st_size != GIT_BYTES:
            _fail("GIT_EXECUTABLE_IDENTITY")
        if hashlib.sha256(GIT_EXECUTABLE.read_bytes()).hexdigest() != GIT_SHA256:
            _fail("GIT_EXECUTABLE_IDENTITY")
        self.root = root.resolve(strict=True)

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

    def run(self, args: list[str], limit: int = MAX_STDOUT) -> bytes:
        if type(args) is not list or any(type(arg) is not str for arg in args):
            _fail("GIT_ARGS_TYPE")
        process = subprocess.Popen(
            [os.fspath(GIT_EXECUTABLE), "-C", os.fspath(self.root), *args],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=(os.name == "posix"),
        )
        if process.stdout is None or process.stderr is None:
            process.kill()
            _fail("GIT_PIPE_SETUP")
        stdout, stderr = bytearray(), bytearray()
        over_out, over_err = [False], [False]
        threads = (
            threading.Thread(target=self._drain, args=(process.stdout, limit, stdout, over_out), daemon=True),
            threading.Thread(target=self._drain, args=(process.stderr, MAX_STDERR, stderr, over_err), daemon=True),
        )
        for thread in threads:
            thread.start()
        try:
            code = process.wait(timeout=TIMEOUT_SECONDS)
        except subprocess.TimeoutExpired as exc:
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
            process.wait(timeout=2)
            raise ManifestError("GIT_TIMEOUT") from exc
        finally:
            for thread in threads:
                thread.join(timeout=2)
        if any(thread.is_alive() for thread in threads):
            _fail("GIT_DRAIN_TIMEOUT")
        if over_out[0]:
            _fail("GIT_STDOUT_LIMIT")
        if over_err[0]:
            _fail("GIT_STDERR_LIMIT")
        if code != 0:
            _fail("GIT_COMMAND_FAILED")
        return bytes(stdout)

    def scalar(self, args: list[str], pattern: re.Pattern[str], code: str) -> str:
        try:
            text = self.run(args, 256).decode("ascii").strip()
        except UnicodeDecodeError as exc:
            raise ManifestError(code + "_FORMAT") from exc
        if pattern.fullmatch(text) is None:
            _fail(code + "_FORMAT")
        return text

    def tree_entries(self, tree: str) -> dict[str, GitEntry]:
        raw = self.run(["ls-tree", "-r", "-z", tree, "--", PAYLOAD_PREFIX], MAX_STDOUT)
        result: dict[str, GitEntry] = {}
        for row in raw.split(b"\0"):
            if not row:
                continue
            try:
                header, path_raw = row.split(b"\t", 1)
                mode, kind, blob = header.decode("ascii").split(" ")
                path = path_raw.decode("utf-8")
            except (UnicodeDecodeError, ValueError) as exc:
                raise ManifestError("GIT_TREE_RECORD_FORMAT") from exc
            _safe_path(path, "GIT_TREE_PATH")
            if mode not in ("100644", "100755") or kind != "blob" or HEX40.fullmatch(blob) is None:
                _fail("GIT_TREE_RECORD_VALUE")
            if path in result:
                _fail("GIT_TREE_DUPLICATE")
            result[path] = GitEntry(mode, kind, blob, path)
        return result

    def blob(self, blob: str, expected: int) -> bytes:
        return self.run(["cat-file", "blob", blob], expected)

    def changed_paths(self, commit: str) -> list[str]:
        raw = self.run(
            ["diff-tree", "--no-commit-id", "--name-only", "-r", "-z", commit],
            MAX_STDOUT,
        )
        try:
            paths = [item.decode("utf-8") for item in raw.split(b"\0") if item]
        except UnicodeDecodeError as exc:
            raise ManifestError("GIT_DIFF_PATH_FORMAT") from exc
        for path in paths:
            _safe_path(path, "GIT_DIFF_PATH")
        return paths

    def entry(self, commit: str, path: str) -> GitEntry:
        raw = self.run(["ls-tree", "-z", commit, "--", path], 4096)
        if not raw.endswith(b"\0") or raw.count(b"\0") != 1:
            _fail("GIT_ENTRY_CARDINALITY")
        try:
            header, path_raw = raw[:-1].split(b"\t", 1)
            mode, kind, blob = header.decode("ascii").split(" ")
            observed_path = path_raw.decode("utf-8")
        except (UnicodeDecodeError, ValueError) as exc:
            raise ManifestError("GIT_ENTRY_FORMAT") from exc
        if (
            observed_path != path
            or mode not in ("100644", "100755")
            or kind != "blob"
            or HEX40.fullmatch(blob) is None
        ):
            _fail("GIT_ENTRY_VALUE")
        return GitEntry(mode, kind, blob, observed_path)


def verify_manifest(raw: object, repository_root: object) -> dict[str, int]:
    document = parse_manifest(raw)
    payloads = validate_document(document)
    repository = RepositoryReader(repository_root)
    payload_commit = repository.scalar(
        ["rev-parse", f"{document['payload_commit']}^{{commit}}"], HEX40, "GIT_PAYLOAD_COMMIT"
    )
    parent = repository.scalar(
        ["rev-parse", f"{payload_commit}^1"], HEX40, "GIT_PAYLOAD_PARENT"
    )
    if parent != REJECTED_PARENT_COMMIT:
        _fail("GIT_REJECTED_PARENT_COMMIT")
    parent_tree = repository.scalar(
        ["rev-parse", f"{parent}^{{tree}}"], HEX40, "GIT_REJECTED_PARENT_TREE"
    )
    if parent_tree != REJECTED_PARENT_TREE:
        _fail("GIT_REJECTED_PARENT_TREE")
    payload_tree = repository.scalar(
        ["rev-parse", f"{payload_commit}^{{tree}}"], HEX40, "GIT_PAYLOAD_TREE"
    )
    if payload_tree != document["payload_tree"]:
        _fail("GIT_PAYLOAD_TREE_VALUE")
    entries = repository.tree_entries(payload_tree)
    expected_paths = set(entries)
    declared_paths = {item["path"] for item in payloads}
    if declared_paths != expected_paths:
        _fail("MANIFEST_PAYLOAD_SET")
    for index, item in enumerate(payloads):
        entry = entries[item["path"]]
        if entry.blob != item["git_blob_sha1"]:
            _fail(f"PAYLOAD_{index}_BLOB_VALUE")
        body = repository.blob(entry.blob, item["bytes"])
        if len(body) != item["bytes"]:
            _fail(f"PAYLOAD_{index}_BYTES_VALUE")
        if hashlib.sha256(body).hexdigest() != item["sha256"]:
            _fail(f"PAYLOAD_{index}_SHA256_VALUE")
    preimage = canonical_preimage(payloads)
    if len(preimage) != document["payload_preimage_bytes"]:
        _fail("MANIFEST_PREIMAGE_BYTES_VALUE")
    if hashlib.sha256(preimage).hexdigest() != document["payload_root_sha256"]:
        _fail("MANIFEST_PAYLOAD_ROOT_VALUE")
    head = repository.scalar(["rev-parse", "HEAD^{commit}"], HEX40, "GIT_HEAD")
    head_parent = repository.scalar(["rev-parse", f"{head}^1"], HEX40, "GIT_HEAD_PARENT")
    if head_parent != payload_commit:
        _fail("GIT_PUBLICATION_PARENT")
    if repository.changed_paths(head) != [MANIFEST_PATH]:
        _fail("GIT_PUBLICATION_LAST_DIFF")
    manifest_entry = repository.entry(head, MANIFEST_PATH)
    manifest_bytes = repository.blob(manifest_entry.blob, len(raw))
    if manifest_bytes != raw:
        _fail("GIT_MANIFEST_BYTES")
    return {"payloads": len(payloads), "repository_reads": len(payloads) + 10}
