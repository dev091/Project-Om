from __future__ import annotations

import hashlib
import json
import os
import selectors
import signal
import stat
import subprocess
import time
import unicodedata
from dataclasses import dataclass


REPOSITORY = "dev091/Project-Om"
OPERATIONS_COMMIT = "d025cbb3446ba040730a8aa26c537d7ecf0ba78b"
AUTHORITY_PATH = "research/operations/authorities/20260916T025659Z-pr67-verifier-v6-authority.json"
AUTHORITY_BLOB = "d7127b45a44594f0830c4d61f4511a5bc829ce50"
AUTHORITY_BYTES = 1026
AUTHORITY_SHA256 = "e4cbd150b580c9a0c51cf6fd0074dd4737157bab7f76c7024b7a4a71bfc43f8d"
TARGET_HEAD = "693e8b3f78d883ea1cbe92113e61886bc2b2c29d"
TARGET_TREE = "f2de6032698cb15944a37c07e6aa12584817473d"
TARGET_PAYLOAD_COMMIT = "90af620170c22d151f1479166304161eab2429eb"
TARGET_PAYLOAD_TREE = "351351edcd819b3095b8b31f0b01b66259b21715"
TARGET_PREFIX = "research/operations/cycles/20260916T025659Z-cycle137-artifacts/integration_verifier_v6_1_recovery/"
TARGET_MANIFEST = TARGET_PREFIX + "artifact-manifest.json"
MAX_OUTPUT = 1 << 20
TIMEOUT_SECONDS = 10.0
HEX40 = frozenset("0123456789abcdef")
WINDOWS_RESERVED = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


class VerificationError(RuntimeError):
    pass


def fail(code: str) -> None:
    raise VerificationError(code)


def exact_text(value: object, code: str) -> str:
    if type(value) is not str:
        fail(code + "_TYPE")
    return value


def exact_int(value: object, code: str) -> int:
    if type(value) is not int:
        fail(code + "_TYPE")
    return value


def safe_text(value: object, code: str) -> str:
    text = exact_text(value, code)
    for char in text:
        point = ord(char)
        if 0xD800 <= point <= 0xDFFF:
            fail(code + "_UNICODE_SCALAR")
        if (point & 0xFFFF) in {0xFFFE, 0xFFFF} or 0xFDD0 <= point <= 0xFDEF:
            fail(code + "_UNICODE_NONCHARACTER")
        if unicodedata.category(char) in {"Cc", "Cf", "Cs"}:
            fail(code + "_UNICODE_CATEGORY")
    return text


def safe_path(value: object, code: str) -> str:
    path = safe_text(value, code)
    if not path or path.startswith(("/", "\\")) or "\\" in path or ":" in path:
        fail(code + "_SHAPE")
    components = path.split("/")
    for component in components:
        if component in {"", ".", ".."} or component.endswith((" ", ".")):
            fail(code + "_COMPONENT")
        stem = component.split(".", 1)[0].rstrip(" .").upper()
        if stem in WINDOWS_RESERVED:
            fail(code + "_WINDOWS_RESERVED")
    return path


def parse_exact(raw: object, code: str) -> object:
    if type(raw) is not bytes:
        fail(code + "_BYTES_TYPE")
    if not raw.endswith(b"\n") or raw.endswith(b"\n\n") or raw.startswith((b" ", b"\t", b"\n")):
        fail(code + "_FRAMING")
    try:
        text = raw.decode("utf-8", "strict")
    except UnicodeError:
        fail(code + "_UTF8")

    def pairs(items: list[tuple[str, object]]) -> dict[str, object]:
        result: dict[str, object] = {}
        for key, value in items:
            if key in result:
                fail(code + "_DUPLICATE_KEY")
            result[key] = value
        return result

    try:
        return json.loads(text, object_pairs_hook=pairs)
    except VerificationError:
        raise
    except (ValueError, TypeError):
        fail(code + "_JSON")


def closed_dict(value: object, keys: set[str], code: str) -> dict[str, object]:
    if type(value) is not dict:
        fail(code + "_TYPE")
    if set(value) != keys:
        fail(code + "_SCHEMA")
    return value


def hex40(value: object, code: str) -> str:
    text = exact_text(value, code)
    if len(text) != 40 or any(char not in HEX40 for char in text):
        fail(code + "_FORMAT")
    return text


def validate_root(root: object, code: str) -> str:
    try:
        raw = os.fspath(root)
    except TypeError:
        fail(code + "_TYPE")
    raw = safe_text(raw, code)
    if not os.path.isabs(raw):
        fail(code + "_ABSOLUTE")
    current = os.path.sep
    for component in [piece for piece in raw.split(os.path.sep) if piece]:
        current = os.path.join(current, component)
        try:
            metadata = os.lstat(current)
        except OSError:
            fail(code + "_MISSING")
        if stat.S_ISLNK(metadata.st_mode):
            fail(code + "_COMPONENT_SYMLINK")
    git_dir = os.path.join(raw, ".git")
    try:
        metadata = os.lstat(git_dir)
    except OSError:
        fail(code + "_GIT_MISSING")
    if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
        fail(code + "_GIT_DIRECTORY")
    return raw


def closed_git_environment() -> dict[str, str]:
    keep = {key: value for key, value in os.environ.items() if key in {"SYSTEMROOT", "WINDIR", "TMP", "TEMP", "TMPDIR"}}
    keep.update({
        "PATH": "/usr/bin:/bin",
        "HOME": "/nonexistent",
        "LANG": "C.UTF-8",
        "LC_ALL": "C.UTF-8",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_OPTIONAL_LOCKS": "0",
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_PROTOCOL_FROM_USER": "0",
    })
    return keep


def run_bounded(command: list[str], *, cap: int = MAX_OUTPUT, timeout: float = TIMEOUT_SECONDS) -> bytes:
    if type(command) is not list or not command or any(type(item) is not str for item in command):
        fail("COMMAND_TYPE")
    process = subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=closed_git_environment(),
        start_new_session=True,
    )
    assert process.stdout is not None and process.stderr is not None
    selector = selectors.DefaultSelector()
    selector.register(process.stdout, selectors.EVENT_READ, "stdout")
    selector.register(process.stderr, selectors.EVENT_READ, "stderr")
    chunks = {"stdout": bytearray(), "stderr": bytearray()}
    deadline = time.monotonic() + timeout
    try:
        while selector.get_map():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                fail("COMMAND_TIMEOUT")
            events = selector.select(min(remaining, 0.1))
            if not events and process.poll() is not None:
                events = [(key, selectors.EVENT_READ) for key in tuple(selector.get_map().values())]
            for key, _ in events:
                block = os.read(key.fileobj.fileno(), 65536)
                if not block:
                    selector.unregister(key.fileobj)
                    continue
                target = chunks[key.data]
                if len(target) + len(block) > cap:
                    fail("COMMAND_" + key.data.upper() + "_LIMIT")
                target.extend(block)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            fail("COMMAND_TIMEOUT")
        return_code = process.wait(timeout=remaining)
        if return_code != 0:
            fail("COMMAND_EXIT")
        return bytes(chunks["stdout"])
    except VerificationError:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (OSError, ProcessLookupError):
            pass
        process.wait()
        raise
    except subprocess.TimeoutExpired:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except (OSError, ProcessLookupError):
            pass
        process.wait()
        fail("COMMAND_TIMEOUT")
    finally:
        selector.close()
        process.stdout.close()
        process.stderr.close()


@dataclass(frozen=True)
class Entry:
    mode: str
    blob: str
    path: str


class GitRepository:
    def __init__(self, root: object, code: str):
        self.root = validate_root(root, code)
        self.code = code
        self.commands = 0

    def run(self, arguments: list[str], cap: int = MAX_OUTPUT) -> bytes:
        self.commands += 1
        command = ["/usr/bin/git", "--git-dir=" + os.path.join(self.root, ".git"), "--work-tree=" + self.root, *arguments]
        return run_bounded(command, cap=cap)

    def scalar(self, arguments: list[str], label: str) -> str:
        raw = self.run(arguments, 128)
        try:
            text = raw.decode("ascii", "strict").strip()
        except UnicodeError:
            fail(self.code + "_" + label + "_ENCODING")
        return text

    def entry(self, revision: str, path: str) -> Entry:
        safe_path(path, self.code + "_PATH")
        raw = self.run(["ls-tree", "-z", revision, "--", path], 4096)
        records = [item for item in raw.split(b"\0") if item]
        if len(records) != 1:
            fail(self.code + "_ENTRY_COUNT")
        try:
            header, found = records[0].split(b"\t", 1)
            mode, kind, blob = header.decode("ascii").split(" ")
            found_text = found.decode("utf-8", "strict")
        except (ValueError, UnicodeError):
            fail(self.code + "_ENTRY_FORMAT")
        if kind != "blob" or found_text != path:
            fail(self.code + "_ENTRY_VALUE")
        return Entry(mode, blob, found_text)

    def recursive_entries(self, revision: str, prefix: str) -> list[Entry]:
        safe_path(prefix.rstrip("/"), self.code + "_PREFIX")
        raw = self.run(["ls-tree", "-r", "-z", revision, "--", prefix], MAX_OUTPUT)
        entries: list[Entry] = []
        for record in [item for item in raw.split(b"\0") if item]:
            try:
                header, found = record.split(b"\t", 1)
                mode, kind, blob = header.decode("ascii").split(" ")
                path = found.decode("utf-8", "strict")
            except (ValueError, UnicodeError):
                fail(self.code + "_INVENTORY_FORMAT")
            safe_path(path, self.code + "_INVENTORY_PATH")
            if kind != "blob" or not path.startswith(prefix):
                fail(self.code + "_INVENTORY_VALUE")
            entries.append(Entry(mode, blob, path))
        return entries


def load_authority(operations_root: object) -> tuple[dict[str, object], int]:
    safe_path(AUTHORITY_PATH, "AUTHORITY_PATH")
    repository = GitRepository(operations_root, "OPERATIONS_ROOT")
    if repository.scalar(["rev-parse", OPERATIONS_COMMIT + "^{commit}"], "COMMIT") != OPERATIONS_COMMIT:
        fail("AUTHORITY_OPERATIONS_COMMIT")
    entry = repository.entry(OPERATIONS_COMMIT, AUTHORITY_PATH)
    if entry.mode != "100644" or entry.blob != AUTHORITY_BLOB:
        fail("AUTHORITY_TREE_IDENTITY")
    body = repository.run(["cat-file", "blob", AUTHORITY_BLOB], AUTHORITY_BYTES + 1)
    if len(body) != AUTHORITY_BYTES or hashlib.sha256(body).hexdigest() != AUTHORITY_SHA256:
        fail("AUTHORITY_BODY_IDENTITY")
    value = closed_dict(parse_exact(body, "AUTHORITY"), {
        "schema_version", "repository", "cycle_id", "source_operations_commit", "rejected_head",
        "rejected_tree", "payload_commit", "payload_tree", "publication_head", "publication_tree",
        "payload_prefix", "manifest_path", "authority_path", "topology",
    }, "AUTHORITY")
    expected = {
        "schema_version": "project-om-immutable-publication-authority-v1",
        "repository": REPOSITORY,
        "authority_path": AUTHORITY_PATH,
        "rejected_head": "4aacfd838e55e3be82df277435a31491b8d54524",
        "rejected_tree": "1470e922ecf01de64a464a37d6e77347f6a1c12e",
        "payload_commit": "b6c2affe54ec689620ff8e445af9d0d6ca1b9131",
        "payload_tree": "af996335df6dc12315e6cff16fb6d1a0482a6e4e",
        "publication_head": "e93419fb95e077f5936a30074afac3e284ffba99",
        "publication_tree": "caf2ce61d7a53cb6e4356a0347be6700fb5689ab",
        "payload_prefix": "research/operations/cycles/20260916T025659Z-cycle137-artifacts/integration_verifier_v6/",
        "manifest_path": "research/operations/cycles/20260916T025659Z-cycle137-artifacts/integration_verifier_v6/artifact-manifest.json",
    }
    for key, expected_value in expected.items():
        if exact_text(value[key], "AUTHORITY_" + key.upper()) != expected_value:
            fail("AUTHORITY_" + key.upper() + "_VALUE")
    for key in ("rejected_head", "rejected_tree", "payload_commit", "payload_tree", "publication_head", "publication_tree"):
        hex40(value[key], "AUTHORITY_" + key.upper())
    safe_path(exact_text(value["payload_prefix"], "AUTHORITY_PAYLOAD_PREFIX").rstrip("/"), "AUTHORITY_PAYLOAD_PREFIX")
    safe_path(value["manifest_path"], "AUTHORITY_MANIFEST_PATH")
    return value, repository.commands


def verify(manifest_raw: object, operations_root: object, candidate_root: object) -> dict[str, int]:
    # Candidate-controlled bytes receive complete typed/path validation before
    # any repository or path-library operation.
    document = closed_dict(parse_exact(manifest_raw, "MANIFEST"), {
        "schema_version", "repository", "cycle_id", "task_id", "payload_commit", "payload_tree",
        "payload_count", "payloads", "payload_root_sha256", "publication_identity_source",
        "phase1", "authenticated_external_bodies", "promotions", "merged", "verdict",
    }, "MANIFEST")
    if exact_text(document["repository"], "MANIFEST_REPOSITORY") != REPOSITORY:
        fail("MANIFEST_REPOSITORY_VALUE")
    if document["phase1"] != "IN_PROGRESS" or document["authenticated_external_bodies"] != "0/4":
        fail("MANIFEST_GATE")
    if exact_int(document["promotions"], "MANIFEST_PROMOTIONS") != 0 or document["merged"] is not False:
        fail("MANIFEST_GATE")
    if hex40(document["payload_commit"], "MANIFEST_PAYLOAD_COMMIT") != TARGET_PAYLOAD_COMMIT:
        fail("MANIFEST_PAYLOAD_COMMIT_VALUE")
    if hex40(document["payload_tree"], "MANIFEST_PAYLOAD_TREE") != TARGET_PAYLOAD_TREE:
        fail("MANIFEST_PAYLOAD_TREE_VALUE")
    source = closed_dict(document["publication_identity_source"], {"operations_commit", "path", "git_blob_sha1"}, "MANIFEST_SOURCE")
    if source != {"operations_commit": OPERATIONS_COMMIT, "path": AUTHORITY_PATH, "git_blob_sha1": AUTHORITY_BLOB}:
        fail("MANIFEST_SOURCE_VALUE")
    payloads = document["payloads"]
    if type(payloads) is not list or exact_int(document["payload_count"], "MANIFEST_COUNT") != len(payloads):
        fail("MANIFEST_PAYLOADS")
    normalized: list[dict[str, object]] = []
    for index, raw in enumerate(payloads):
        item = closed_dict(raw, {"path", "mode", "git_blob_sha1", "bytes", "sha256"}, f"PAYLOAD_{index}")
        path = safe_path(item["path"], f"PAYLOAD_{index}_PATH")
        mode = exact_text(item["mode"], f"PAYLOAD_{index}_MODE")
        blob = hex40(item["git_blob_sha1"], f"PAYLOAD_{index}_BLOB")
        size = exact_int(item["bytes"], f"PAYLOAD_{index}_BYTES")
        sha = exact_text(item["sha256"], f"PAYLOAD_{index}_SHA")
        if not path.startswith(TARGET_PREFIX) or path == TARGET_MANIFEST or mode not in {"100644", "100755"}:
            fail(f"PAYLOAD_{index}_IDENTITY")
        if size < 0 or size > MAX_OUTPUT or len(sha) != 64 or any(c not in HEX40 for c in sha):
            fail(f"PAYLOAD_{index}_IDENTITY")
        normalized.append({"path": path, "mode": mode, "git_blob_sha1": blob, "bytes": size, "sha256": sha})
    paths = [str(item["path"]) for item in normalized]
    if paths != sorted(paths, key=lambda item: item.encode("utf-8")) or len(paths) != len(set(paths)):
        fail("MANIFEST_PAYLOAD_ORDER_OR_DUPLICATE")
    preimage = b"".join(json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode() + b"\n" for item in normalized)
    if hashlib.sha256(preimage).hexdigest() != exact_text(document["payload_root_sha256"], "MANIFEST_ROOT"):
        fail("MANIFEST_ROOT_VALUE")

    # Authority comes only from the exact operations commit/path/blob/body.
    # It is loaded before any candidate-repository object exists.
    authority, operations_commands = load_authority(operations_root)
    repository = GitRepository(candidate_root, "CANDIDATE_ROOT")
    if repository.scalar(["rev-parse", "HEAD^{commit}"], "HEAD") != TARGET_HEAD:
        fail("TARGET_HEAD")
    if repository.scalar(["rev-parse", "HEAD^{tree}"], "TREE") != TARGET_TREE:
        fail("TARGET_TREE")
    if repository.scalar(["rev-parse", "HEAD^"], "PARENT") != TARGET_PAYLOAD_COMMIT:
        fail("TARGET_PARENT")
    if repository.scalar(["rev-parse", TARGET_PAYLOAD_COMMIT + "^{tree}"], "PAYLOAD_TREE") != TARGET_PAYLOAD_TREE:
        fail("TARGET_PAYLOAD_TREE")
    if repository.scalar(["rev-parse", TARGET_PAYLOAD_COMMIT + "^"], "AUTHORITY_PARENT") != authority["publication_head"]:
        fail("TARGET_AUTHORITY_PARENT")
    if repository.scalar(["rev-parse", str(authority["publication_head"]) + "^{tree}"], "AUTHORITY_TREE") != authority["publication_tree"]:
        fail("TARGET_AUTHORITY_TREE")
    observed = repository.recursive_entries(TARGET_PAYLOAD_COMMIT, TARGET_PREFIX)
    observed_map = {entry.path: entry for entry in observed}
    if len(observed_map) != len(observed) or set(observed_map) != set(paths):
        fail("MANIFEST_PAYLOAD_SET")
    for index, item in enumerate(normalized):
        entry = observed_map[str(item["path"])]
        if entry.mode != item["mode"] or entry.blob != item["git_blob_sha1"]:
            fail(f"PAYLOAD_{index}_TREE_IDENTITY")
        body = repository.run(["cat-file", "blob", entry.blob], int(item["bytes"]) + 1)
        if len(body) != item["bytes"] or hashlib.sha256(body).hexdigest() != item["sha256"]:
            fail(f"PAYLOAD_{index}_BODY_IDENTITY")
    manifest_entry = repository.entry(TARGET_HEAD, TARGET_MANIFEST)
    if repository.run(["cat-file", "blob", manifest_entry.blob], len(manifest_raw) + 1) != manifest_raw:
        fail("MANIFEST_REPOSITORY_BYTES")
    return {"payloads": len(normalized), "operations_git_commands": operations_commands, "candidate_git_commands": repository.commands}
