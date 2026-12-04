#!/usr/bin/env python3
"""Bounded, read-only Project OM context preflight; never grants release authority.

Use an already-authorized GitHub CLI: python3 tools/om_context_preflight.py --pr 81
No credentials are provisioned, no research bodies are executed, no writes occur.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import subprocess
import time
from datetime import datetime, timezone
from typing import Any, Callable

REPOSITORY = "dev091/Project-Om"
OPS = "om-research-operations"
INDEX = "research/operations/lookup/index.json"
SOURCES = tuple("research/operations/" + name for name in
                ("execution-state.json", "current-state.json", "state.json"))
SHA = re.compile(r"[0-9a-f]{40}\Z")
MAX_DOCUMENT_BYTES = 65536
MAX_OUTPUT_BYTES = 16384


class ReadError(Exception):
    def __init__(self, code: str, target: str):
        self.code, self.target = code, target
        super().__init__(f"{code}: {target}")


def strict_json(text: str, target: str) -> Any:
    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate key")
            result[key] = value
        return result
    def constant(_: str) -> Any:
        raise ValueError("nonfinite constant")
    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=constant)
    except (ValueError, TypeError, RecursionError) as exc:
        raise ReadError("INVALID_JSON", target) from exc


class GitHubReadOnly:
    """Two attempts only for transient errors; no retries for auth or missing tools."""
    def __init__(self, runner: Callable[..., Any] = subprocess.run,
                 pause: Callable[[float], None] = time.sleep):
        self.runner, self.pause = runner, pause

    def __call__(self, endpoint: str) -> Any:
        prefix = f"repos/{REPOSITORY}/"
        if not endpoint.startswith(prefix):
            raise ReadError("UNEXPECTED_REPOSITORY", endpoint)
        for attempt in range(2):
            try:
                proc = self.runner(
                    ["gh", "api", "--hostname", "github.com", "--method", "GET", endpoint],
                    check=False, capture_output=True, text=True, timeout=25)
            except FileNotFoundError as exc:
                raise ReadError("CLI_UNAVAILABLE", endpoint) from exc
            except subprocess.TimeoutExpired:
                code = "TIMEOUT"
            else:
                if proc.returncode == 0:
                    return strict_json(proc.stdout, endpoint)
                message = proc.stderr.lower()
                if "rate limit" in message or "http 429" in message:
                    code = "RATE_LIMITED"
                elif "http 401" in message or "gh auth login" in message or "gh_token" in message:
                    code = "AUTH_REQUIRED"
                elif "http 403" in message:
                    code = "ACCESS_DENIED"
                elif "http 404" in message:
                    code = "NOT_FOUND_OR_NOT_AUTHORIZED"
                elif re.search(r"http 50[0234]", message):
                    code = "TRANSIENT_HTTP_ERROR"
                else:
                    code = "READ_FAILED"
            if attempt == 0 and code in {"TIMEOUT", "TRANSIENT_HTTP_ERROR"}:
                self.pause(0.5)
                continue
            raise ReadError(code, endpoint)
        raise AssertionError("unreachable")


def blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def valid_sha(value: Any, target: str) -> str:
    if not isinstance(value, str) or SHA.fullmatch(value) is None:
        raise ReadError("INVALID_GIT_IDENTITY", target)
    return value


def metadata(value: Any, target: str) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("type") != "file":
        raise ReadError("NOT_A_REGULAR_FILE", target)
    valid_sha(value.get("sha"), target)
    if type(value.get("size")) is not int or value["size"] < 0:
        raise ReadError("INVALID_FILE_SIZE", target)
    return value


def read_small(get: Callable[[str], Any], endpoint: str) -> tuple[str, dict[str, Any]]:
    item = metadata(get(endpoint), endpoint)
    if item["size"] > MAX_DOCUMENT_BYTES:
        raise ReadError("DOCUMENT_TOO_LARGE_USE_BLOB_READER", endpoint)
    payload = item
    if (not item.get("content") and item["size"] > 0) or item.get("encoding") == "none":
        payload = get(f"repos/{REPOSITORY}/git/blobs/{item['sha']}")
        if not isinstance(payload, dict) or payload.get("sha") != item["sha"] or payload.get("size") != item["size"]:
            raise ReadError("BLOB_IDENTITY_MISMATCH", endpoint)
    if payload.get("encoding") != "base64" or not isinstance(payload.get("content"), str):
        raise ReadError("UNSUPPORTED_BODY_ENCODING", endpoint)
    try:
        data = base64.b64decode("".join(payload["content"].split()), validate=True)
    except ValueError as exc:
        raise ReadError("INVALID_BASE64", endpoint) from exc
    if len(data) != item["size"]:
        raise ReadError("BODY_SIZE_MISMATCH", endpoint)
    if blob_sha(data) != item["sha"]:
        raise ReadError("BODY_HASH_MISMATCH", endpoint)
    try:
        text = data.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise ReadError("INVALID_UTF8", endpoint) from exc
    if not text.strip():
        raise ReadError("EMPTY_DOCUMENT", endpoint)
    return text, {"sha": item["sha"], "bytes": item["size"], "integrity": "PASS"}


def preflight(get: Callable[[str], Any], pr: int = 81) -> dict[str, Any]:
    if type(pr) is not int or pr < 1:
        raise ReadError("INVALID_PR_NUMBER", "pr")
    root = f"repos/{REPOSITORY}/"
    result: dict[str, Any] = {
        "schema": "om-context-preflight/v1", "repository": REPOSITORY,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(), "errors": [],
        "authority": "READ_ONLY_NO_SCIENTIFIC_OR_RUNTIME_ACCEPTANCE",
        "large_ledger_bodies_read": 0,
    }

    def capture(name: str, operation: Callable[[], Any]) -> Any:
        try:
            return operation()
        except ReadError as exc:
            result["errors"].append({"check": name, "code": exc.code, "target": exc.target})
        except (KeyError, TypeError, AttributeError, ValueError) as exc:
            result["errors"].append({"check": name, "code": "MALFORMED_RESPONSE", "target": name})
        return None

    def resolve(branch: str) -> str:
        return valid_sha(get(root + "branches/" + branch)["commit"]["sha"], branch)

    refs = {branch: capture(branch, lambda b=branch: resolve(b)) for branch in ("main", OPS)}
    result["refs"] = refs
    if not all(refs.values()):
        result["lookup_status"] = "BLOCKED"
        return result
    result["documents"] = {}
    for branch, path in (("main", "README.md"), ("main", "validation/phase1-status.md"),
                         (OPS, "CONTEXT-RECOVERY.md")):
        endpoint = root + f"contents/{path}?ref={refs[branch]}"
        value = capture(path, lambda e=endpoint: read_small(get, e))
        if value:
            result["documents"][branch + ":" + path] = value[1]

    def check_index() -> dict[str, Any]:
        text, identity = read_small(get, root + f"contents/{INDEX}?ref={refs[OPS]}")
        index = strict_json(text, INDEX)
        if (not isinstance(index, dict) or index.get("schema") != "om-context-index/v1"
                or index.get("repository") != REPOSITORY):
            raise ReadError("INVALID_INDEX", INDEX)
        valid_sha(index.get("source_commit"), INDEX)
        entries = index.get("sources")
        if (not isinstance(entries, list) or len(entries) != len(SOURCES)
                or any(not isinstance(item, dict) for item in entries)
                or {item.get("path") for item in entries} != set(SOURCES)):
            raise ReadError("INCOMPLETE_INDEX", INDEX)
        listing = get(root + f"contents/research/operations?ref={refs[OPS]}")
        if not isinstance(listing, list):
            raise ReadError("INVALID_DIRECTORY_METADATA", "research/operations")
        current_files = {}
        for entry in listing:
            if isinstance(entry, dict) and entry.get("path") in SOURCES:
                if entry["path"] in current_files:
                    raise ReadError("DUPLICATE_DIRECTORY_ENTRY", entry["path"])
                current_files[entry["path"]] = entry
        compared = []
        for item in entries:
            path = item["path"]
            valid_sha(item.get("git_blob_sha"), path)
            if type(item.get("bytes")) is not int or item["bytes"] < 0 or item.get("source_commit") != index["source_commit"]:
                raise ReadError("INVALID_INDEX", path)
            if path not in current_files:
                raise ReadError("SOURCE_METADATA_UNAVAILABLE", path)
            current = metadata(current_files[path], path)
            compared.append({"path": path, "current_sha": current["sha"], "bytes": current["size"],
                             "matches_index": current["sha"] == item["git_blob_sha"] and current["size"] == item["bytes"]})
        fresh = all(item["matches_index"] for item in compared)
        return {"status": "CURRENT" if fresh else "STALE_DO_NOT_USE", "identity": identity,
                "source_commit": index["source_commit"], "current_sources": compared,
                "route": "INDEX_ALLOWED" if fresh else "PINNED_BLOB_READER_REQUIRED"}
    result["index"] = capture("index", check_index)

    def check_pr() -> dict[str, Any]:
        item = get(root + f"pulls/{pr}")
        head = valid_sha(item["head"]["sha"], f"pulls/{pr}")
        reviews = get(root + f"pulls/{pr}/reviews?per_page=100")
        runs = get(root + f"actions/runs?head_sha={head}&per_page=20")
        if not isinstance(reviews, list) or not isinstance(runs.get("workflow_runs"), list):
            raise ReadError("INVALID_REVIEW_OR_CI_RESPONSE", f"pulls/{pr}")
        exact = [run for run in runs["workflow_runs"] if run.get("head_sha") == head]
        head_recheck = valid_sha(get(root + f"pulls/{pr}")["head"]["sha"], f"pulls/{pr}")
        return {"number": pr, "head_sha": head, "head_changed_during_read": head_recheck != head, "state": item["state"], "draft": item["draft"],
                "merged": item["merged"], "reviews_page_complete": len(reviews) < 100,
                "exact_head_review_states": [r.get("state") for r in reviews if r.get("commit_id") == head][:100],
                "independent_safety_metrology_acceptance": "NOT_INFERRED_FROM_CI_OR_GENERIC_REVIEWS",
                "ci_page_complete": type(runs.get("total_count")) is int and runs["total_count"] <= len(runs["workflow_runs"]),
                "exact_head_runs": [{key: run.get(key) for key in ("id", "name", "event", "status", "conclusion")} for run in exact[:20]]}
    result["pull_request"] = capture("pull_request", check_pr)
    final_refs = {branch: capture("ref_recheck:" + branch, lambda b=branch: resolve(b)) for branch in refs}
    result["refs_changed_during_read"] = refs != final_refs
    if result["errors"]:
        result["lookup_status"] = "PARTIAL_WITH_TYPED_ERRORS"
    elif result["refs_changed_during_read"] or result["pull_request"]["head_changed_during_read"]:
        result["lookup_status"] = "SNAPSHOT_ONLY_RETRY_REQUIRED"
    elif result["index"]["status"] == "STALE_DO_NOT_USE":
        result["lookup_status"] = "READABLE_STALE_INDEX_EXCLUDED"
    else:
        result["lookup_status"] = "READABLE"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr", type=int, default=81)
    args = parser.parse_args()
    try:
        result = preflight(GitHubReadOnly(), args.pr)
    except ReadError as exc:
        result = {"lookup_status": "BLOCKED", "errors": [{"code": exc.code, "target": exc.target}]}
    text = json.dumps(result, ensure_ascii=True, indent=2)
    if len(text.encode()) > MAX_OUTPUT_BYTES:
        print(json.dumps({"lookup_status": "BLOCKED", "errors": [{"code": "OUTPUT_TOO_LARGE"}]}))
        return 2
    print(text)
    return 0 if result["lookup_status"] in {"READABLE", "READABLE_STALE_INDEX_EXCLUDED"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
