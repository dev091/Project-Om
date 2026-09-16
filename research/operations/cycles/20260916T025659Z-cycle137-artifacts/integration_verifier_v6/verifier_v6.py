from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import stat
import subprocess
import unicodedata
from dataclasses import dataclass
from typing import Any


SCHEMA = "project-om-cycle-artifact-manifest-v4"
AUTHORITY_SCHEMA = "project-om-immutable-publication-authority-v1"
REPOSITORY = "dev091/Project-Om"
REJECTED_HEAD = "4aacfd838e55e3be82df277435a31491b8d54524"
REJECTED_TREE = "1470e922ecf01de64a464a37d6e77347f6a1c12e"
PREFIX = "research/operations/cycles/20260916T025659Z-cycle137-artifacts/integration_verifier_v6/"
MANIFEST_PATH = PREFIX + "artifact-manifest.json"
AUTHORITY_PATH = PREFIX + "immutable-authority.json"
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
GIT = pathlib.Path("/usr/bin/git")
MAX_OUTPUT = 1_048_576
BLOCKED_GIT_ENV = (
    "GIT_DIR", "GIT_COMMON_DIR", "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_NAMESPACE",
    "GIT_CONFIG", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM",
    "GIT_CONFIG_NOSYSTEM", "GIT_CEILING_DIRECTORIES",
    "GIT_DISCOVERY_ACROSS_FILESYSTEM", "GIT_INDEX_FILE",
    "GIT_WORK_TREE", "GIT_SHALLOW_FILE", "GIT_REPLACE_REF_BASE",
)


class VerificationError(ValueError):
    pass


def fail(code: str) -> None:
    raise VerificationError(code)


def exact_dict(value: object, keys: set[str], code: str) -> dict[str, Any]:
    if type(value) is not dict:
        fail(code + "_TYPE")
    if set(value) != keys:
        fail(code + "_SCHEMA")
    return value


def exact_str(value: object, code: str) -> str:
    if type(value) is not str:
        fail(code + "_TYPE")
    return value


def exact_int(value: object, code: str) -> int:
    if type(value) is not int:
        fail(code + "_TYPE")
    return value


def safe_path(value: object, code: str) -> str:
    path = exact_str(value, code)
    try:
        encoded = path.encode("utf-8", "strict")
    except UnicodeEncodeError as exc:
        raise VerificationError(code + "_UNICODE_SCALAR") from exc
    if not path or len(encoded) > 4096:
        fail(code + "_LENGTH")
    if path.startswith(("/", "\\")) or "\\" in path or "\x00" in path:
        fail(code + "_ABSOLUTE_OR_SEPARATOR")
    if len(path) > 1 and path[0].isalpha() and path[1] == ":":
        fail(code + "_DRIVE")
    if any(part in ("", ".", "..") or part.endswith((" ", ".")) for part in path.split("/")):
        fail(code + "_SEGMENT")
    if any(unicodedata.category(ch) in {"Cc", "Cf", "Cs"} for ch in path):
        fail(code + "_CONTROL")
    return path


def parse_exact(raw: object, code: str) -> dict[str, Any]:
    if type(raw) is not bytes:
        fail(code + "_BYTES_TYPE")
    if not raw.endswith(b"\n") or raw.endswith(b"\n\n") or raw[:1] in b" \t\r\n":
        fail(code + "_FRAMING")
    def pairs(rows: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for key, value in rows:
            if key in out:
                fail(code + "_DUPLICATE_KEY")
            out[key] = value
        return out
    try:
        value = json.loads(raw[:-1].decode("utf-8", "strict"), object_pairs_hook=pairs,
                           parse_constant=lambda _: fail(code + "_NONFINITE"))
    except VerificationError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise VerificationError(code + "_JSON") from exc
    if type(value) is not dict:
        fail(code + "_TYPE")
    return value


@dataclass(frozen=True)
class Entry:
    mode: str
    blob: str
    path: str


class Repository:
    def __init__(self, root: object):
        if type(root) is not pathlib.PosixPath:
            fail("ROOT_TYPE")
        absolute = root.absolute()
        current = pathlib.Path(absolute.anchor)
        for part in absolute.parts[1:]:
            current /= part
            try:
                observed = os.lstat(current)
            except OSError as exc:
                raise VerificationError("ROOT_COMPONENT_LSTAT") from exc
            if stat.S_ISLNK(observed.st_mode):
                fail("ROOT_COMPONENT_SYMLINK")
        if not absolute.is_dir():
            fail("ROOT_NOT_DIRECTORY")
        self.root = absolute
        self.env = {"HOME": os.fspath(absolute), "PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C"}

    def run(self, args: list[str], limit: int = MAX_OUTPUT) -> bytes:
        if type(args) is not list or any(type(x) is not str for x in args):
            fail("GIT_ARGS_TYPE")
        for key in os.environ:
            if key in BLOCKED_GIT_ENV or key.startswith("GIT_CONFIG_KEY_") or key.startswith("GIT_CONFIG_VALUE_"):
                continue
        try:
            result = subprocess.run(
                [os.fspath(GIT), "-c", "core.hooksPath=/dev/null", "-C", os.fspath(self.root), *args],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                env=self.env, timeout=10, check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise VerificationError("GIT_EXECUTION") from exc
        if len(result.stdout) > limit:
            fail("GIT_STDOUT_LIMIT")
        if len(result.stderr) > 16384:
            fail("GIT_STDERR_LIMIT")
        if result.returncode:
            fail("GIT_COMMAND_FAILED")
        return result.stdout

    def scalar(self, args: list[str], code: str) -> str:
        try:
            value = self.run(args, 256).decode("ascii").strip()
        except UnicodeDecodeError as exc:
            raise VerificationError(code + "_FORMAT") from exc
        if HEX40.fullmatch(value) is None:
            fail(code + "_FORMAT")
        return value

    def entry(self, revision: str, path: str) -> Entry:
        safe_path(path, "ENTRY_PATH")
        raw = self.run(["ls-tree", "-z", revision, "--", path], 8192)
        if not raw.endswith(b"\0") or raw.count(b"\0") != 1:
            fail("ENTRY_CARDINALITY")
        try:
            header, raw_path = raw[:-1].split(b"\t", 1)
            mode, kind, blob = header.decode("ascii").split(" ")
            observed = raw_path.decode("utf-8", "strict")
        except (UnicodeDecodeError, ValueError) as exc:
            raise VerificationError("ENTRY_FORMAT") from exc
        if observed != path or kind != "blob" or mode not in {"100644", "100755"} or HEX40.fullmatch(blob) is None:
            fail("ENTRY_VALUE")
        return Entry(mode, blob, observed)


def validate_authority(raw: object) -> dict[str, Any]:
    record = exact_dict(parse_exact(raw, "AUTHORITY"), {
        "schema_version", "repository", "cycle_id", "source_operations_commit",
        "rejected_head", "rejected_tree", "payload_commit", "payload_tree",
        "publication_head", "publication_tree", "payload_prefix", "manifest_path",
        "authority_path", "topology"
    }, "AUTHORITY")
    fixed = {
        "schema_version": AUTHORITY_SCHEMA, "repository": REPOSITORY,
        "cycle_id": "20260916T025659Z-cycle137",
        "source_operations_commit": "e523fea495c0e68d64fdce319b45df756e423425",
        "rejected_head": REJECTED_HEAD, "rejected_tree": REJECTED_TREE,
        "payload_prefix": PREFIX, "manifest_path": MANIFEST_PATH, "authority_path": AUTHORITY_PATH,
        "topology": "rejected-head -> payload-commit -> publication-head",
    }
    for key, expected in fixed.items():
        if exact_str(record[key], "AUTHORITY_" + key.upper()) != expected:
            fail("AUTHORITY_" + key.upper() + "_VALUE")
    for key in ("payload_commit", "payload_tree", "publication_head", "publication_tree"):
        if HEX40.fullmatch(exact_str(record[key], "AUTHORITY_" + key.upper())) is None:
            fail("AUTHORITY_" + key.upper() + "_FORMAT")
    return record


def verify(manifest_raw: object, authority_raw: object, root: object) -> dict[str, int]:
    authority = validate_authority(authority_raw)
    document = exact_dict(parse_exact(manifest_raw, "MANIFEST"), {
        "schema_version", "repository", "cycle_id", "payload_commit", "payload_tree",
        "publication_head", "publication_tree", "payload_count", "payloads", "payload_root_sha256",
        "phase1", "authenticated_external_bodies", "promotions", "merged", "verdict"
    }, "MANIFEST")
    expected = {
        "schema_version": SCHEMA, "repository": REPOSITORY,
        "cycle_id": "20260916T025659Z-cycle137", "phase1": "IN_PROGRESS",
        "authenticated_external_bodies": "0/4", "verdict": "PASS_BOUNDED_CANDIDATE_REQUIRES_REVIEWS",
    }
    for key, value in expected.items():
        if exact_str(document[key], "MANIFEST_" + key.upper()) != value:
            fail("MANIFEST_" + key.upper() + "_VALUE")
    if exact_int(document["promotions"], "MANIFEST_PROMOTIONS") != 0 or document["merged"] is not False:
        fail("MANIFEST_GATE_VALUE")
    for key in ("payload_commit", "payload_tree", "publication_head", "publication_tree"):
        if exact_str(document[key], "MANIFEST_" + key.upper()) != authority[key]:
            fail("MANIFEST_" + key.upper() + "_AUTHORITY")
    payloads = document["payloads"]
    if type(payloads) is not list or exact_int(document["payload_count"], "MANIFEST_COUNT") != len(payloads):
        fail("MANIFEST_PAYLOADS")
    normalized = []
    for i, item in enumerate(payloads):
        item = exact_dict(item, {"path", "mode", "git_blob_sha1", "bytes", "sha256"}, f"PAYLOAD_{i}")
        path = safe_path(item["path"], f"PAYLOAD_{i}_PATH")
        if not path.startswith(PREFIX) or path in {MANIFEST_PATH, AUTHORITY_PATH}:
            fail(f"PAYLOAD_{i}_SCOPE")
        mode = exact_str(item["mode"], f"PAYLOAD_{i}_MODE")
        if mode not in {"100644", "100755"}:
            fail(f"PAYLOAD_{i}_MODE_VALUE")
        blob = exact_str(item["git_blob_sha1"], f"PAYLOAD_{i}_BLOB")
        sha = exact_str(item["sha256"], f"PAYLOAD_{i}_SHA")
        size = exact_int(item["bytes"], f"PAYLOAD_{i}_BYTES")
        if HEX40.fullmatch(blob) is None or HEX64.fullmatch(sha) is None or size < 0 or size > MAX_OUTPUT:
            fail(f"PAYLOAD_{i}_IDENTITY")
        normalized.append({"path": path, "mode": mode, "git_blob_sha1": blob, "bytes": size, "sha256": sha})
    paths = [x["path"] for x in normalized]
    if paths != sorted(paths, key=lambda x: x.encode("utf-8")) or len(paths) != len(set(paths)):
        fail("MANIFEST_PAYLOAD_ORDER_OR_DUPLICATE")
    preimage = b"".join(json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode() + b"\n" for x in normalized)
    if hashlib.sha256(preimage).hexdigest() != exact_str(document["payload_root_sha256"], "MANIFEST_ROOT"):
        fail("MANIFEST_ROOT_VALUE")
    repo = Repository(root)
    head = repo.scalar(["rev-parse", "HEAD^{commit}"], "HEAD")
    if head != authority["publication_head"]:
        fail("PUBLICATION_HEAD_AUTHORITY")
    if repo.scalar(["rev-parse", "HEAD^{tree}"], "HEAD_TREE") != authority["publication_tree"]:
        fail("PUBLICATION_TREE_AUTHORITY")
    if repo.scalar(["rev-parse", "HEAD^1"], "PAYLOAD_PARENT") != authority["payload_commit"]:
        fail("PAYLOAD_COMMIT_AUTHORITY")
    if repo.scalar(["rev-parse", "HEAD^1^{tree}"], "PAYLOAD_TREE") != authority["payload_tree"]:
        fail("PAYLOAD_TREE_AUTHORITY")
    if repo.scalar(["rev-parse", "HEAD^2"], "REJECTED_PARENT") != REJECTED_HEAD:
        fail("REJECTED_HEAD_AUTHORITY")
    if repo.scalar(["rev-parse", "HEAD^2^{tree}"], "REJECTED_TREE") != REJECTED_TREE:
        fail("REJECTED_TREE_AUTHORITY")
    for i, item in enumerate(normalized):
        entry = repo.entry(authority["payload_commit"], item["path"])
        if entry.mode != item["mode"] or entry.blob != item["git_blob_sha1"]:
            fail(f"PAYLOAD_{i}_TREE_IDENTITY")
        body = repo.run(["cat-file", "blob", entry.blob], item["bytes"] + 1)
        if len(body) != item["bytes"] or hashlib.sha256(body).hexdigest() != item["sha256"]:
            fail(f"PAYLOAD_{i}_BODY_IDENTITY")
    authority_entry = repo.entry(authority["publication_head"], AUTHORITY_PATH)
    manifest_entry = repo.entry(authority["publication_head"], MANIFEST_PATH)
    if repo.run(["cat-file", "blob", authority_entry.blob], len(authority_raw) + 1) != authority_raw:
        fail("AUTHORITY_REPOSITORY_BYTES")
    if repo.run(["cat-file", "blob", manifest_entry.blob], len(manifest_raw) + 1) != manifest_raw:
        fail("MANIFEST_REPOSITORY_BYTES")
    return {"payloads": len(normalized), "repository_reads": len(normalized) + 12}
