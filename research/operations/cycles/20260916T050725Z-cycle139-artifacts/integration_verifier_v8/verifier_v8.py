from __future__ import annotations

import hashlib
import json
import os
import re
import selectors
import signal
import stat
import subprocess
import time
import unicodedata
from dataclasses import dataclass


REPOSITORY = "dev091/Project-Om"
OPERATIONS_COMMIT = "d025cbb3446ba040730a8aa26c537d7ecf0ba78b"
OPERATIONS_TREE = "e0194b9bf6b319b54da332b8322ea5cf2439e19a"
AUTHORITY_PATH = "research/operations/authorities/20260916T025659Z-pr67-verifier-v6-authority.json"
AUTHORITY_BLOB = "d7127b45a44594f0830c4d61f4511a5bc829ce50"
AUTHORITY_BYTES = 1026
AUTHORITY_SHA256 = "e4cbd150b580c9a0c51cf6fd0074dd4737157bab7f76c7024b7a4a71bfc43f8d"
TARGET_HEAD = "3b29017f475cc5531263e025146d1ddb6a457c31"
TARGET_TREE = "ce8c0958996a1e8263291c281a4485532bcca7d0"
TARGET_PAYLOAD_COMMIT = "8099ed0906d2f9c2ffb5f33929374bfd974631d9"
TARGET_PAYLOAD_TREE = "ed8304848065665f10eabb9eb5a879046eef513b"
TARGET_BASE_HEAD = "693e8b3f78d883ea1cbe92113e61886bc2b2c29d"
TARGET_BASE_TREE = "f2de6032698cb15944a37c07e6aa12584817473d"
TARGET_BASE_PAYLOAD = "90af620170c22d151f1479166304161eab2429eb"
TARGET_BASE_PAYLOAD_TREE = "351351edcd819b3095b8b31f0b01b66259b21715"
TARGET_PREFIX = "research/operations/cycles/20260916T040711Z-cycle138-artifacts/integration_verifier_v7/"
TARGET_MANIFEST = TARGET_PREFIX + "artifact-manifest.json"
MAX_OUTPUT = 1 << 20
TIMEOUT_SECONDS = 10.0
HEX40 = frozenset("0123456789abcdef")
REF = re.compile(r"refs/(?:heads|tags)/[A-Za-z0-9._/-]+\Z")
SECTION = re.compile(r'\[([A-Za-z0-9.-]+)(?:\s+"([^"\\]*)")?\]\Z')
SETTING = re.compile(r"([A-Za-z][A-Za-z0-9.-]*)(?:\s*=\s*(.*))?\Z")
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
    for component in path.split("/"):
        if component in {"", ".", ".."} or component.endswith((" ", ".")):
            fail(code + "_COMPONENT")
        if component.split(".", 1)[0].rstrip(" .").upper() in WINDOWS_RESERVED:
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
        return json.loads(text, object_pairs_hook=pairs, parse_constant=lambda _: fail(code + "_NONFINITE"))
    except VerificationError:
        raise
    except (ValueError, TypeError, RecursionError):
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


def _regular_bytes(path: str, code: str, cap: int) -> bytes:
    try:
        metadata = os.lstat(path)
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_size > cap:
            fail(code + "_FILE")
        with open(path, "rb", buffering=0) as stream:
            body = stream.read(cap + 1)
    except VerificationError:
        raise
    except OSError:
        fail(code + "_READ")
    if len(body) > cap:
        fail(code + "_LIMIT")
    return body


def validate_root(root: object, code: str) -> str:
    try:
        raw = safe_text(os.fspath(root), code)
    except TypeError:
        fail(code + "_TYPE")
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
    for relative in (".git", ".git/objects"):
        try:
            metadata = os.lstat(os.path.join(raw, relative))
        except OSError:
            fail(code + "_GIT_MISSING")
        if stat.S_ISLNK(metadata.st_mode) or not stat.S_ISDIR(metadata.st_mode):
            fail(code + "_GIT_DIRECTORY")
    return raw


def _metadata_absent(git_dir: str, relative: str, code: str) -> None:
    path = os.path.join(git_dir, *relative.split("/"))
    if os.path.lexists(path):
        fail(code)


def _validate_config(git_dir: str, code: str) -> None:
    body = _regular_bytes(os.path.join(git_dir, "config"), code + "_CONFIG", 65536)
    try:
        text = body.decode("utf-8", "strict")
    except UnicodeError:
        fail(code + "_CONFIG_UTF8")
    section: tuple[str, str | None] | None = None
    allowed = {
        "core": {"repositoryformatversion", "filemode", "bare", "logallrefupdates", "ignorecase", "precomposeunicode", "symlinks"},
        "remote": {"url", "pushurl", "fetch", "mirror", "tagopt"},
        "branch": {"remote", "merge", "rebase", "description"},
        "user": {"name", "email", "signingkey"},
    }
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        match = SECTION.fullmatch(line)
        if match:
            section = (match.group(1).lower(), match.group(2))
            if section[0] not in allowed:
                fail(code + "_CONFIG_POLICY")
            continue
        match = SETTING.fullmatch(line)
        if section is None or match is None or raw_line.rstrip().endswith("\\"):
            fail(code + "_CONFIG_SYNTAX")
        key, value = match.group(1).lower(), match.group(2)
        if key not in allowed[section[0]]:
            fail(code + "_CONFIG_POLICY")
        normalized = "true" if value is None else value.strip().lower()
        if section[0] == "core" and key == "repositoryformatversion" and normalized != "0":
            fail(code + "_CONFIG_FORMAT_VERSION")
        if section[0] == "core" and key == "bare" and normalized not in {"false", "no", "off", "0"}:
            fail(code + "_CONFIG_BARE")


def _resolve_head(git_dir: str, code: str) -> str:
    raw = _regular_bytes(os.path.join(git_dir, "HEAD"), code + "_HEAD", 512)
    try:
        value = raw.decode("ascii", "strict").strip()
    except UnicodeError:
        fail(code + "_HEAD_ENCODING")
    if value.startswith("ref: "):
        reference = value[5:]
        if REF.fullmatch(reference) is None or ".." in reference or "//" in reference:
            fail(code + "_HEAD_REF")
        loose = os.path.join(git_dir, *reference.split("/"))
        if os.path.lexists(loose):
            raw = _regular_bytes(loose, code + "_HEAD_REF", 128)
            try:
                value = raw.decode("ascii", "strict").strip()
            except UnicodeError:
                fail(code + "_HEAD_REF_ENCODING")
        else:
            packed = _regular_bytes(os.path.join(git_dir, "packed-refs"), code + "_PACKED_REFS", MAX_OUTPUT)
            matches = []
            for line in packed.decode("ascii", "strict").splitlines():
                if line and not line.startswith(("#", "^")):
                    fields = line.split(" ")
                    if len(fields) == 2 and fields[1] == reference:
                        matches.append(fields[0])
            if len(matches) != 1:
                fail(code + "_HEAD_REF_COUNT")
            value = matches[0]
    return hex40(value, code + "_HEAD_OID")


def validate_repository_metadata(root: str, code: str) -> str:
    git_dir = os.path.join(root, ".git")
    for relative, suffix in (
        ("commondir", "COMMONDIR"), ("config.worktree", "WORKTREE_CONFIG"),
        ("shallow", "SHALLOW"), ("info/grafts", "GRAFTS"),
        ("objects/info/alternates", "ALTERNATES"),
        ("objects/info/http-alternates", "HTTP_ALTERNATES"),
        ("refs/replace", "REPLACE_REFS"),
    ):
        _metadata_absent(git_dir, relative, code + "_" + suffix)
    _validate_config(git_dir, code)
    packed_path = os.path.join(git_dir, "packed-refs")
    if os.path.lexists(packed_path):
        packed = _regular_bytes(packed_path, code + "_PACKED_REFS", MAX_OUTPUT)
        try:
            lines = packed.decode("ascii", "strict").splitlines()
        except UnicodeError:
            fail(code + "_PACKED_REFS_ENCODING")
        if any(" refs/replace/" in line for line in lines):
            fail(code + "_PACKED_REPLACE_REFS")
    return _resolve_head(git_dir, code)


def closed_git_environment(git_dir: str) -> dict[str, str]:
    keep = {key: value for key, value in os.environ.items() if key in {"SYSTEMROOT", "WINDIR", "TMP", "TEMP", "TMPDIR"}}
    keep.update({
        "PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null",
        "GIT_NO_REPLACE_OBJECTS": "1", "GIT_SHALLOW_FILE": "/dev/null",
        "GIT_OBJECT_DIRECTORY": os.path.join(git_dir, "objects"),
        "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "GIT_PROTOCOL_FROM_USER": "0",
    })
    return keep


def run_bounded(command: list[str], *, env: dict[str, str] | None = None, cap: int = MAX_OUTPUT, timeout: float = TIMEOUT_SECONDS) -> bytes:
    if type(command) is not list or not command or any(type(item) is not str for item in command):
        fail("COMMAND_TYPE")
    process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               env=env if env is not None else closed_git_environment("/nonexistent"), start_new_session=True)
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
        if process.wait(timeout=remaining) != 0:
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


@dataclass(frozen=True)
class CommitIdentity:
    tree: str
    parents: tuple[str, ...]


class GitRepository:
    def __init__(self, root: object, code: str):
        self.root = validate_root(root, code)
        self.code = code
        self.git_dir = os.path.join(self.root, ".git")
        self.head = validate_repository_metadata(self.root, code)
        self.commands = 0

    def run(self, arguments: list[str], cap: int = MAX_OUTPUT) -> bytes:
        self.commands += 1
        command = [
            "/usr/bin/git", "--no-replace-objects", "-c", "core.hooksPath=/dev/null",
            "-c", "core.commitGraph=false", "-c", "core.multiPackIndex=false",
            "--git-dir=" + self.git_dir, "--work-tree=" + self.root, *arguments,
        ]
        return run_bounded(command, env=closed_git_environment(self.git_dir), cap=cap)

    def commit(self, oid: str, label: str) -> CommitIdentity:
        hex40(oid, self.code + "_" + label + "_OID")
        raw = self.run(["cat-file", "commit", oid], 65536)
        header = raw.split(b"\n\n", 1)[0].splitlines()
        trees: list[str] = []
        parents: list[str] = []
        for line in header:
            if line.startswith(b"tree "):
                trees.append(line[5:].decode("ascii", "strict"))
            elif line.startswith(b"parent "):
                parents.append(line[7:].decode("ascii", "strict"))
        if len(trees) != 1:
            fail(self.code + "_" + label + "_TREE_COUNT")
        return CommitIdentity(hex40(trees[0], self.code + "_" + label + "_TREE"),
                              tuple(hex40(parent, self.code + "_" + label + "_PARENT") for parent in parents))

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
        return Entry(mode, hex40(blob, self.code + "_ENTRY_BLOB"), found_text)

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
            entries.append(Entry(mode, hex40(blob, self.code + "_INVENTORY_BLOB"), path))
        return entries


def load_authority(operations_root: object) -> tuple[dict[str, object], int]:
    safe_path(AUTHORITY_PATH, "AUTHORITY_PATH")
    repository = GitRepository(operations_root, "OPERATIONS_ROOT")
    if repository.head != OPERATIONS_COMMIT:
        fail("AUTHORITY_OPERATIONS_HEAD")
    commit = repository.commit(OPERATIONS_COMMIT, "COMMIT")
    if commit.tree != OPERATIONS_TREE:
        fail("AUTHORITY_OPERATIONS_TREE")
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
        "schema_version": "project-om-immutable-publication-authority-v1", "repository": REPOSITORY,
        "authority_path": AUTHORITY_PATH, "publication_head": "e93419fb95e077f5936a30074afac3e284ffba99",
        "publication_tree": "caf2ce61d7a53cb6e4356a0347be6700fb5689ab",
    }
    for key, expected_value in expected.items():
        if exact_text(value[key], "AUTHORITY_" + key.upper()) != expected_value:
            fail("AUTHORITY_" + key.upper() + "_VALUE")
    return value, repository.commands


def verify(manifest_raw: object, operations_root: object, candidate_root: object) -> dict[str, int]:
    document = closed_dict(parse_exact(manifest_raw, "MANIFEST"), {
        "schema_version", "repository", "cycle_id", "task_id", "payload_commit", "payload_tree",
        "payload_count", "payloads", "payload_root_sha256", "authority_source", "rejected_target",
        "phase1", "authenticated_external_bodies", "promotions", "merged", "verdict",
    }, "MANIFEST")
    if exact_text(document["schema_version"], "MANIFEST_SCHEMA_VERSION") != "project-om-cycle-artifact-manifest-v5":
        fail("MANIFEST_SCHEMA_VERSION_VALUE")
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
    source = closed_dict(document["authority_source"], {"operations_commit", "path", "git_blob_sha1", "bytes", "sha256"}, "MANIFEST_SOURCE")
    if source != {"operations_commit": OPERATIONS_COMMIT, "path": AUTHORITY_PATH, "git_blob_sha1": AUTHORITY_BLOB,
                  "bytes": AUTHORITY_BYTES, "sha256": AUTHORITY_SHA256}:
        fail("MANIFEST_SOURCE_VALUE")
    rejected = closed_dict(document["rejected_target"], {"pr", "head", "tree"}, "MANIFEST_REJECTED")
    if rejected != {"pr": 68, "head": TARGET_BASE_HEAD, "tree": TARGET_BASE_TREE}:
        fail("MANIFEST_REJECTED_VALUE")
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
        if size < 0 or size > MAX_OUTPUT or len(sha) != 64 or any(char not in HEX40 for char in sha):
            fail(f"PAYLOAD_{index}_IDENTITY")
        normalized.append({"path": path, "mode": mode, "git_blob_sha1": blob, "bytes": size, "sha256": sha})
    paths = [str(item["path"]) for item in normalized]
    if paths != sorted(paths, key=lambda item: item.encode("utf-8")) or len(paths) != len(set(paths)):
        fail("MANIFEST_PAYLOAD_ORDER_OR_DUPLICATE")
    preimage = b"".join(json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode() + b"\n" for item in normalized)
    if hashlib.sha256(preimage).hexdigest() != exact_text(document["payload_root_sha256"], "MANIFEST_ROOT"):
        fail("MANIFEST_ROOT_VALUE")

    authority, operations_commands = load_authority(operations_root)
    repository = GitRepository(candidate_root, "CANDIDATE_ROOT")
    if repository.head != TARGET_HEAD:
        fail("TARGET_HEAD")
    chain = (
        (TARGET_HEAD, TARGET_TREE, (TARGET_PAYLOAD_COMMIT,), "HEAD"),
        (TARGET_PAYLOAD_COMMIT, TARGET_PAYLOAD_TREE, (TARGET_BASE_HEAD,), "PAYLOAD"),
        (TARGET_BASE_HEAD, TARGET_BASE_TREE, (TARGET_BASE_PAYLOAD,), "BASE"),
        (TARGET_BASE_PAYLOAD, TARGET_BASE_PAYLOAD_TREE, (authority["publication_head"],), "BASE_PAYLOAD"),
        (str(authority["publication_head"]), str(authority["publication_tree"]),
         (str(authority["payload_commit"]),), "AUTHORITY_PUBLICATION"),
    )
    for oid, tree, parents, label in chain:
        identity = repository.commit(oid, label)
        if identity.tree != tree or identity.parents != parents:
            fail("TARGET_" + label + "_IDENTITY")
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
    if manifest_entry.mode != "100644" or manifest_entry.blob != "e2b9fcfcc50416ddc07231e4173217f7b97b5441":
        fail("MANIFEST_TREE_IDENTITY")
    if repository.run(["cat-file", "blob", manifest_entry.blob], len(manifest_raw) + 1) != manifest_raw:
        fail("MANIFEST_REPOSITORY_BYTES")
    return {"payloads": len(normalized), "operations_git_commands": operations_commands,
            "candidate_git_commands": repository.commands}
