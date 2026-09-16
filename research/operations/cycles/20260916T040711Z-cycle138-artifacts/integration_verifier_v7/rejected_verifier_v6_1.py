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
CYCLE_ID = "20260916T025659Z-cycle137"
SOURCE_OPERATIONS_COMMIT = "e523fea495c0e68d64fdce319b45df756e423425"
AUTHORITY_OPERATIONS_COMMIT = "d025cbb3446ba040730a8aa26c537d7ecf0ba78b"
AUTHORITY_BLOB = "d7127b45a44594f0830c4d61f4511a5bc829ce50"
REJECTED_HEAD = "4aacfd838e55e3be82df277435a31491b8d54524"
REJECTED_TREE = "1470e922ecf01de64a464a37d6e77347f6a1c12e"
PREFIX = "research/operations/cycles/20260916T025659Z-cycle137-artifacts/integration_verifier_v6/"
MANIFEST_PATH = PREFIX + "artifact-manifest.json"
EXTERNAL_AUTHORITY_PATH = "research/operations/authorities/20260916T025659Z-pr67-verifier-v6-authority.json"
ZERO40 = "0" * 40
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
GIT = pathlib.Path("/usr/bin/git")
MAX_OUTPUT = 1_048_576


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
        value = json.loads(
            raw[:-1].decode("utf-8", "strict"),
            object_pairs_hook=pairs,
            parse_constant=lambda _: fail(code + "_NONFINITE"),
        )
    except VerificationError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise VerificationError(code + "_JSON") from exc
    if type(value) is not dict:
        fail(code + "_TYPE")
    return value


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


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
        self.env = {
            "HOME": os.fspath(absolute),
            "PATH": "/usr/bin:/bin",
            "LANG": "C",
            "LC_ALL": "C",
            "GIT_CONFIG_NOSYSTEM": "1",
        }

    def run(self, args: list[str], limit: int = MAX_OUTPUT) -> bytes:
        if type(args) is not list or any(type(x) is not str for x in args):
            fail("GIT_ARGS_TYPE")
        try:
            result = subprocess.run(
                [os.fspath(GIT), "-c", "core.hooksPath=/dev/null", "-C", os.fspath(self.root), *args],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                env=self.env,
                timeout=10,
                check=False,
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

    def recursive_entries(self, revision: str, prefix: str) -> list[Entry]:
        safe_path(prefix.rstrip("/"), "PREFIX")
        raw = self.run(["ls-tree", "-r", "-z", revision, "--", prefix], MAX_OUTPUT)
        rows = []
        for record in raw.split(b"\0"):
            if not record:
                continue
            try:
                header, raw_path = record.split(b"\t", 1)
                mode, kind, blob = header.decode("ascii").split(" ")
                path = raw_path.decode("utf-8", "strict")
            except (UnicodeDecodeError, ValueError) as exc:
                raise VerificationError("TREE_FORMAT") from exc
            if kind != "blob" or mode not in {"100644", "100755"} or HEX40.fullmatch(blob) is None:
                fail("TREE_ENTRY_VALUE")
            safe_path(path, "TREE_PATH")
            rows.append(Entry(mode, blob, path))
        return rows


def validate_authority(raw: object) -> dict[str, Any]:
    if type(raw) is not bytes:
        fail("AUTHORITY_BYTES_TYPE")
    if git_blob_sha1(raw) != AUTHORITY_BLOB:
        fail("AUTHORITY_BLOB_IDENTITY")
    record = exact_dict(
        parse_exact(raw, "AUTHORITY"),
        {
            "schema_version", "repository", "cycle_id", "source_operations_commit",
            "rejected_head", "rejected_tree", "payload_commit", "payload_tree",
            "publication_head", "publication_tree", "payload_prefix", "manifest_path",
            "authority_path", "topology",
        },
        "AUTHORITY",
    )
    fixed = {
        "schema_version": AUTHORITY_SCHEMA,
        "repository": REPOSITORY,
        "cycle_id": CYCLE_ID,
        "source_operations_commit": SOURCE_OPERATIONS_COMMIT,
        "rejected_head": REJECTED_HEAD,
        "rejected_tree": REJECTED_TREE,
        "payload_prefix": PREFIX,
        "manifest_path": MANIFEST_PATH,
        "authority_path": EXTERNAL_AUTHORITY_PATH,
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
    document = exact_dict(
        parse_exact(manifest_raw, "MANIFEST"),
        {
            "schema_version", "repository", "cycle_id", "payload_commit", "payload_tree",
            "publication_head", "publication_tree", "payload_count", "payloads", "payload_root_sha256",
            "phase1", "authenticated_external_bodies", "promotions", "merged", "verdict",
        },
        "MANIFEST",
    )
    expected = {
        "schema_version": SCHEMA,
        "repository": REPOSITORY,
        "cycle_id": CYCLE_ID,
        "phase1": "IN_PROGRESS",
        "authenticated_external_bodies": "0/4",
        "verdict": "PASS_BOUNDED_CANDIDATE_REQUIRES_REVIEWS",
    }
    for key, value in expected.items():
        if exact_str(document[key], "MANIFEST_" + key.upper()) != value:
            fail("MANIFEST_" + key.upper() + "_VALUE")
    if exact_int(document["promotions"], "MANIFEST_PROMOTIONS") != 0 or document["merged"] is not False:
        fail("MANIFEST_GATE_VALUE")
    if document["publication_head"] != ZERO40 or document["publication_tree"] != ZERO40:
        fail("MANIFEST_SELF_AUTHORITY_FORBIDDEN")
    for key in ("payload_commit", "payload_tree"):
        if exact_str(document[key], "MANIFEST_" + key.upper()) != authority[key]:
            fail("MANIFEST_" + key.upper() + "_AUTHORITY")
    payloads = document["payloads"]
    if type(payloads) is not list or exact_int(document["payload_count"], "MANIFEST_COUNT") != len(payloads):
        fail("MANIFEST_PAYLOADS")
    normalized = []
    for i, raw_item in enumerate(payloads):
        item = exact_dict(raw_item, {"path", "mode", "git_blob_sha1", "bytes", "sha256"}, f"PAYLOAD_{i}")
        path = safe_path(item["path"], f"PAYLOAD_{i}_PATH")
        if not path.startswith(PREFIX) or path == MANIFEST_PATH:
            fail(f"PAYLOAD_{i}_SCOPE")
        mode = exact_str(item["mode"], f"PAYLOAD_{i}_MODE")
        blob = exact_str(item["git_blob_sha1"], f"PAYLOAD_{i}_BLOB")
        sha = exact_str(item["sha256"], f"PAYLOAD_{i}_SHA")
        size = exact_int(item["bytes"], f"PAYLOAD_{i}_BYTES")
        if mode not in {"100644", "100755"} or HEX40.fullmatch(blob) is None or HEX64.fullmatch(sha) is None:
            fail(f"PAYLOAD_{i}_IDENTITY")
        if size < 0 or size > MAX_OUTPUT:
            fail(f"PAYLOAD_{i}_SIZE")
        normalized.append({"path": path, "mode": mode, "git_blob_sha1": blob, "bytes": size, "sha256": sha})
    paths = [item["path"] for item in normalized]
    if paths != sorted(paths, key=lambda x: x.encode("utf-8")) or len(paths) != len(set(paths)):
        fail("MANIFEST_PAYLOAD_ORDER_OR_DUPLICATE")
    preimage = b"".join(
        json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"
        for item in normalized
    )
    if hashlib.sha256(preimage).hexdigest() != exact_str(document["payload_root_sha256"], "MANIFEST_ROOT"):
        fail("MANIFEST_ROOT_VALUE")

    repo = Repository(root)
    if repo.scalar(["rev-parse", "HEAD^{commit}"], "HEAD") != authority["publication_head"]:
        fail("PUBLICATION_HEAD_AUTHORITY")
    if repo.scalar(["rev-parse", "HEAD^{tree}"], "HEAD_TREE") != authority["publication_tree"]:
        fail("PUBLICATION_TREE_AUTHORITY")
    if repo.scalar(["rev-parse", "HEAD^"], "PAYLOAD_PARENT") != authority["payload_commit"]:
        fail("PAYLOAD_COMMIT_AUTHORITY")
    if repo.scalar(["rev-parse", authority["payload_commit"] + "^"], "REJECTED_PARENT") != REJECTED_HEAD:
        fail("REJECTED_HEAD_AUTHORITY")
    if repo.scalar(["rev-parse", authority["payload_commit"] + "^{tree}"], "PAYLOAD_TREE") != authority["payload_tree"]:
        fail("PAYLOAD_TREE_AUTHORITY")
    if repo.scalar(["rev-parse", REJECTED_HEAD + "^{tree}"], "REJECTED_TREE") != REJECTED_TREE:
        fail("REJECTED_TREE_AUTHORITY")
    if repo.scalar(["rev-parse", REJECTED_HEAD + "^{tree}"], "REJECTED_TREE_REPEAT") != authority["rejected_tree"]:
        fail("AUTHORITY_REJECTED_TREE")
    if authority["rejected_tree"] == authority["payload_tree"]:
        fail("PAYLOAD_TREE_NOT_NEW")
    if authority["publication_tree"] == authority["payload_tree"]:
        fail("PUBLICATION_TREE_NOT_NEW")

    observed_entries = repo.recursive_entries(authority["payload_commit"], PREFIX)
    observed_map = {entry.path: entry for entry in observed_entries}
    if set(observed_map) != set(paths) or len(observed_entries) != len(paths):
        fail("MANIFEST_PAYLOAD_SET")
    for i, item in enumerate(normalized):
        entry = observed_map[item["path"]]
        if entry.mode != item["mode"] or entry.blob != item["git_blob_sha1"]:
            fail(f"PAYLOAD_{i}_TREE_IDENTITY")
        body = repo.run(["cat-file", "blob", entry.blob], item["bytes"] + 1)
        if len(body) != item["bytes"] or hashlib.sha256(body).hexdigest() != item["sha256"]:
            fail(f"PAYLOAD_{i}_BODY_IDENTITY")
    manifest_entry = repo.entry(authority["publication_head"], MANIFEST_PATH)
    if repo.run(["cat-file", "blob", manifest_entry.blob], len(manifest_raw) + 1) != manifest_raw:
        fail("MANIFEST_REPOSITORY_BYTES")
    # Seven scalar topology reads, one recursive inventory, one body read per
    # payload, one manifest entry read, and one manifest-body read.
    return {"payloads": len(normalized), "git_commands": len(normalized) + 10}
