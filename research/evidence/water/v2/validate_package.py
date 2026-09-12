"""Fail-closed validator for the versioned safe-water source package."""

from __future__ import annotations

import copy
from configparser import ConfigParser, Error as ConfigError
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from hashlib import sha1, sha256
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from typing import Any, Mapping, NamedTuple
from urllib.parse import urlsplit


PACKAGE_DIR = Path(__file__).resolve().parent
DEFAULT_PACKAGE = PACKAGE_DIR / "source-package.json"
AUTHORITY_PATH = "research/evidence/water/v2/trust-authority.json"
AUTHORITY_BLOB_SHA1 = "746a69ab3fc6bc91e1b8340975f0b437ec02d254"
TRUSTED_GIT = Path("/usr/bin/git")
ID_PATTERN = re.compile(r"^[A-Z][A-Z0-9_-]*:[A-Za-z0-9][A-Za-z0-9._-]*(?::[A-Za-z0-9][A-Za-z0-9._-]*)+$")
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
SHA1_PATTERN = re.compile(r"^[0-9a-f]{40}$")
FORBIDDEN_CLAIM_PATTERNS = (
    "physical production capability",
    "arbitrary matter",
    "creation from nothing",
    "guaranteed yield",
    "practical controllability",
    "solver capability",
)
TARGET_AUTHORITY_SCHEMA = "project-om-external-target-authority-v1"
AUTHORIZED_TARGET_STATUS = "AUTHORIZED_TARGET_BINDING_FOR_INDEPENDENT_REVIEW"
TARGET_AUTHORITY_KEYS = frozenset(
    {
        "schema_version",
        "authority_repository",
        "operations_checkpoint",
        "authority_path",
        "target_repository",
        "target_revision",
        "target_tree",
        "allowed_raw_origins",
        "review_result_revision",
        "review_result_path",
        "review_result_blob",
        "authorization_status",
    }
)
EXPECTED_PREDECESSOR_REVIEW = {
    "task_id": "phase1-water-source-package-6-review-recovery-1/safety_ethics_governance::skeptic_red_team",
    "agent_id": "safety_ethics_governance::skeptic_red_team",
    "status": "failed",
    "disposition": "REJECT",
    "pr": 14,
    "revision": "5ab905f1d05e413067e793b82ed4e6205c71c7f7",
    "tree": "a190b1728f1106881dd5461a287317e4983ee6eb",
}


class WaterSourcePackageError(ValueError):
    """The source package is incomplete, inconsistent, or unauthenticated."""


class TargetAuthority(NamedTuple):
    """Immutable target identity loaded from a separate operations checkout."""

    authority_repository_revision: str
    authority_repository_tree: str
    authority_path: str
    authority_blob_sha1: str
    authority_bytes_sha256: str
    target_repository: str
    target_revision: str
    target_tree: str
    allowed_raw_origins: tuple[str, ...]
    operations_checkpoint: str
    review_result_revision: str
    review_result_path: str
    review_result_blob: str


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise WaterSourcePackageError(message)


def _load_json_without_duplicate_members(payload: bytes | str, label: str) -> Any:
    """Parse JSON while rejecting duplicate object members at every depth."""

    def reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise WaterSourcePackageError(f"{label} contains duplicate JSON member: {key}")
            result[key] = value
        return result

    try:
        return json.loads(payload, object_pairs_hook=reject_duplicates)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise WaterSourcePackageError(f"{label} is invalid JSON") from exc


def _index(items: list[Mapping[str, Any]], field: str, prefix: str) -> dict[str, Mapping[str, Any]]:
    _require(isinstance(items, list), f"{field} collection must be a list")
    result: dict[str, Mapping[str, Any]] = {}
    for item in items:
        _require(isinstance(item, Mapping), f"{field} entry must be an object")
        identifier = item.get(field)
        _require(isinstance(identifier, str) and identifier.startswith(prefix + ":") and ID_PATTERN.fullmatch(identifier) is not None, f"invalid {field}")
        _require(identifier not in result, f"duplicate {field}: {identifier}")
        result[identifier] = item
    return result


def _parse_utc(value: str, field: str) -> datetime:
    _require(isinstance(value, str) and value.endswith("Z"), f"{field} must be canonical UTC")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise WaterSourcePackageError(f"{field} must be ISO-8601 UTC") from exc
    _require(parsed.tzinfo is not None, f"{field} must be timezone-aware")
    return parsed


def _git_blob_sha1(payload: bytes) -> str:
    return sha1(f"blob {len(payload)}\0".encode("ascii") + payload).hexdigest()


def _git(root: Path, *arguments: str, binary: bool = False) -> subprocess.CompletedProcess:
    """Run a fixed Git binary with an allowlisted environment."""

    _require(TRUSTED_GIT.is_file(), "trusted Git executable is unavailable")
    root = root.resolve(strict=True)
    environment = {
        "HOME": "/nonexistent",
        "LANG": "C",
        "LC_ALL": "C",
        "PATH": "/usr/bin:/bin",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_CONFIG_COUNT": "0",
        "GIT_NO_REPLACE_OBJECTS": "1",
        "GIT_OPTIONAL_LOCKS": "0",
    }
    try:
        return subprocess.run(
            [str(TRUSTED_GIT), "-C", str(root), *arguments],
            check=True,
            capture_output=True,
            text=not binary,
            env=environment,
            timeout=5,
        )
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise WaterSourcePackageError("repository authority is unavailable") from exc


def _git_line(root: Path, *arguments: str) -> str:
    completed = _git(root, *arguments)
    lines = [line for line in completed.stdout.splitlines() if line]
    _require(len(lines) == 1, "repository query did not return exactly one identity")
    return lines[0]


def _tracked_blob(root: Path, revision: str, path: str) -> str:
    """Resolve one path from an authenticated commit, never from the index."""

    completed = _git(root, "ls-tree", revision, "--", path)
    rows = [line for line in completed.stdout.splitlines() if line]
    _require(len(rows) == 1, "repository path is not uniquely committed")
    fields = rows[0].split()
    _require(len(fields) >= 4 and fields[1] == "blob", "repository path is not a committed blob")
    return fields[2]


def _commit_tree(root: Path, revision: str, expected_tree: str | None = None) -> str:
    _git(root, "cat-file", "-e", f"{revision}^{{commit}}")
    tree = _git_line(root, "rev-parse", f"{revision}^{{tree}}")
    _require(SHA1_PATTERN.fullmatch(tree) is not None, "invalid repository tree identity")
    if expected_tree is not None:
        _require(tree == expected_tree, "commit does not resolve to the authoritative tree")
    _git(root, "cat-file", "-e", f"{tree}^{{tree}}")
    return tree


def _authority_commit_changes_path(root: Path, revision: str, path: str) -> bool:
    """Require the selected issuance commit itself to create/change the record."""

    completed = _git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", revision, "--", path)
    return completed.stdout.splitlines() == [path]


def _raw_origin(root: Path) -> str:
    """Read origin literally from the repository config, with includes disabled.

    ``git remote get-url`` applies ``url.*.insteadOf`` rewrites.  Repository
    identity must instead be based on the stored raw value.  The fixed Git
    process is used only to locate the repository config; Python then reads
    exactly that file and deliberately ignores all system/global/include
    configuration.
    """

    # Repository identity lives in the common Git directory. A linked
    # worktree's per-worktree gitdir has no repository config and must not be
    # mistaken for the common directory.
    common_dir = Path(
        _git_line(root, "rev-parse", "--path-format=absolute", "--git-common-dir")
    ).resolve(strict=True)
    config_path = common_dir / "config"
    _require(config_path.is_file(), "repository-local Git config is unavailable")
    parser = ConfigParser(interpolation=None, strict=True)
    parser.optionxform = str
    try:
        with config_path.open("r", encoding="utf-8") as stream:
            parser.read_file(stream)
    except (OSError, UnicodeError, ConfigError) as exc:
        raise WaterSourcePackageError("repository-local Git config is invalid") from exc
    sections = parser.sections()
    lowered_sections = tuple(section.casefold() for section in sections)
    _require(
        not any(section == "include" or section.startswith("includeif ") for section in lowered_sections),
        "repository-local Git config includes are forbidden",
    )
    _require(
        not any(section == "url" or section.startswith('url "') for section in lowered_sections),
        "repository-local Git URL rewrites are forbidden",
    )
    section = 'remote "origin"'
    _require(parser.has_section(section), "raw origin is missing")
    raw_options = dict(parser[section])
    options = {key.casefold(): value for key, value in raw_options.items()}
    _require(len(options) == len(raw_options), "duplicate case-insensitive origin option")
    _require(
        set(options) <= {"url", "fetch", "pushurl", "tagopt", "mirror", "promisor", "partialclonefilter"},
        "unexpected origin configuration",
    )
    _require("url" in options and "pushurl" not in options, "raw origin is missing or ambiguous")
    raw = options["url"].strip()
    _require(raw and "\n" not in raw and "\r" not in raw, "raw origin is invalid")
    return raw


def load_target_authority(
    *,
    authority_repository_root: Path,
    authority_repository_revision: str,
    authority_repository_tree: str,
    authority_path: str,
    authority_blob_sha1: str,
    authority_bytes_sha256: str,
) -> TargetAuthority:
    """Load one exact authority blob from a separate operations checkout.

    The caller provides immutable Git/blob identities, never an
    ``authenticated`` boolean.  The authority bytes are read from the named
    commit, not from the authority worktree.  Selecting those identities is an
    orchestrator trust-boundary decision and is retained in every result.
    """

    root = authority_repository_root.resolve(strict=True)
    _require(SHA1_PATTERN.fullmatch(authority_repository_revision) is not None, "invalid authority repository revision")
    _require(SHA1_PATTERN.fullmatch(authority_repository_tree) is not None, "invalid authority repository tree")
    _require(SHA1_PATTERN.fullmatch(authority_blob_sha1) is not None, "invalid authority blob identity")
    _require(SHA256_PATTERN.fullmatch(authority_bytes_sha256) is not None, "invalid authority byte identity")
    _require(PurePosixPath(authority_path).parts[:3] == ("research", "operations", "authorities"), "authority path is outside operations authority records")
    _require(_git_line(root, "rev-parse", "--is-inside-work-tree") == "true", "authority root is not a Git worktree")
    _require(Path(_git_line(root, "rev-parse", "--show-toplevel")).resolve(strict=True) == root, "authority root is not its repository top level")
    _require(_raw_origin(root) in ("https://github.com/dev091/Project-Om.git", "git@github.com:dev091/Project-Om.git"), "authority repository raw origin mismatch")
    authority_tree = _commit_tree(root, authority_repository_revision, authority_repository_tree)
    _require(_tracked_blob(root, authority_repository_revision, authority_path) == authority_blob_sha1, "authority path/blob mismatch")
    _require(
        _authority_commit_changes_path(root, authority_repository_revision, authority_path),
        "selected authority revision does not issue the authority path",
    )
    payload = _committed_bytes(root, authority_repository_revision, authority_path)
    _require(_git_blob_sha1(payload) == authority_blob_sha1, "authority Git blob bytes mismatch")
    _require(sha256(payload).hexdigest() == authority_bytes_sha256, "authority byte digest mismatch")
    record = _load_json_without_duplicate_members(payload, "target authority")
    _require(isinstance(record, Mapping), "target authority must be an object")
    _require(set(record) == TARGET_AUTHORITY_KEYS, "target authority schema fields mismatch")
    _require(record.get("schema_version") == TARGET_AUTHORITY_SCHEMA, "unknown target authority schema")
    _require(record.get("authorization_status") == AUTHORIZED_TARGET_STATUS, "target authority is not authorized")
    _require(record.get("authority_repository") == "dev091/Project-Om", "target authority repository mismatch")
    operations_checkpoint = record.get("operations_checkpoint")
    _require(SHA1_PATTERN.fullmatch(str(operations_checkpoint)) is not None, "invalid operations authorization checkpoint")
    try:
        _git(root, "merge-base", "--is-ancestor", str(operations_checkpoint), authority_repository_revision)
    except WaterSourcePackageError as exc:
        raise WaterSourcePackageError("operations checkpoint is not an ancestor of target authority") from exc
    _require(record.get("authority_path") == authority_path, "target authority path mismatch")
    target_revision = record.get("target_revision")
    target_tree = record.get("target_tree")
    _require(SHA1_PATTERN.fullmatch(str(target_revision)) is not None, "invalid target revision")
    _require(SHA1_PATTERN.fullmatch(str(target_tree)) is not None, "invalid target tree")
    origins = record.get("allowed_raw_origins")
    _require(isinstance(origins, list) and origins and len(origins) == len(set(origins)), "invalid raw-origin authority")
    _require(set(origins) <= {"https://github.com/dev091/Project-Om.git", "git@github.com:dev091/Project-Om.git"}, "noncanonical raw origin in authority")
    review_result_revision = record.get("review_result_revision")
    review_result_path = record.get("review_result_path")
    review_result_blob = record.get("review_result_blob")
    _require(review_result_revision == operations_checkpoint, "review result revision is not the authorization checkpoint")
    _require(
        isinstance(review_result_path, str)
        and PurePosixPath(review_result_path).parts[:3] == ("research", "operations", "results"),
        "review result path is outside operations results",
    )
    _require(SHA1_PATTERN.fullmatch(str(review_result_blob)) is not None, "invalid review result identity")
    _require(
        _tracked_blob(root, str(review_result_revision), review_result_path) == review_result_blob,
        "review result path/blob mismatch",
    )
    review_payload = _committed_bytes(root, str(review_result_revision), review_result_path)
    review = _load_json_without_duplicate_members(review_payload, "predecessor review result")
    _require(isinstance(review, Mapping), "predecessor review result must be an object")
    target = review.get("target")
    _require(isinstance(target, Mapping), "predecessor review target is missing")
    _require(review.get("task_id") == EXPECTED_PREDECESSOR_REVIEW["task_id"], "predecessor review task mismatch")
    _require(review.get("agent_id") == EXPECTED_PREDECESSOR_REVIEW["agent_id"], "predecessor review agent mismatch")
    _require(review.get("status") == EXPECTED_PREDECESSOR_REVIEW["status"], "predecessor review status mismatch")
    _require(review.get("disposition") == EXPECTED_PREDECESSOR_REVIEW["disposition"], "predecessor review disposition mismatch")
    _require(target.get("pr") == EXPECTED_PREDECESSOR_REVIEW["pr"], "predecessor review PR mismatch")
    _require(target.get("revision") == EXPECTED_PREDECESSOR_REVIEW["revision"], "predecessor review revision mismatch")
    _require(target.get("tree") == EXPECTED_PREDECESSOR_REVIEW["tree"], "predecessor review tree mismatch")
    return TargetAuthority(
        authority_repository_revision=authority_repository_revision,
        authority_repository_tree=authority_tree,
        authority_path=authority_path,
        authority_blob_sha1=authority_blob_sha1,
        authority_bytes_sha256=authority_bytes_sha256,
        target_repository=str(record.get("target_repository")),
        target_revision=str(target_revision),
        target_tree=str(target_tree),
        allowed_raw_origins=tuple(origins),
        operations_checkpoint=str(operations_checkpoint),
        review_result_revision=str(review_result_revision),
        review_result_path=review_result_path,
        review_result_blob=str(review_result_blob),
    )


def _bind_repository(root: Path, authority: Mapping[str, Any], target_authority: TargetAuthority) -> tuple[str, str]:
    expected_repository = authority.get("repository")
    _require(expected_repository == "dev091/Project-Om", "trust authority repository mismatch")
    _require(_git_line(root, "rev-parse", "--is-inside-work-tree") == "true", "authority root is not a Git worktree")
    top = Path(_git_line(root, "rev-parse", "--show-toplevel")).resolve(strict=True)
    _require(top == root.resolve(strict=True), "authority root is not the repository top level")

    _require(target_authority.target_repository == expected_repository, "external target repository mismatch")
    _require(_raw_origin(root) in target_authority.allowed_raw_origins, "raw origin does not identify the authoritative repository")

    target_revision = target_authority.target_revision
    target_tree = _commit_tree(root, target_revision, target_authority.target_tree)
    head_revision = _git_line(root, "rev-parse", "HEAD^{commit}")
    _require(head_revision == target_revision, "checked-out HEAD is not the externally authorized target revision")
    _require(_git_line(root, "rev-parse", "HEAD^{tree}") == target_tree, "checked-out target tree mismatch")
    return target_revision, target_tree


def _committed_bytes(root: Path, revision: str, path: str) -> bytes:
    _tracked_blob(root, revision, path)
    return _git(root, "cat-file", "blob", f"{revision}:{path}", binary=True).stdout


def _load_authority(root: Path, target_authority: TargetAuthority) -> tuple[Mapping[str, Any], Mapping[str, Any], str, str]:
    authority_path = root / AUTHORITY_PATH
    _require(authority_path.is_file(), "missing repository trust authority")
    authority_bytes = authority_path.read_bytes()
    authority_blob = _git_blob_sha1(authority_bytes)
    _require(authority_blob == AUTHORITY_BLOB_SHA1, "trust authority bytes changed")
    authority = _load_json_without_duplicate_members(authority_bytes, "trust authority")
    _require(authority.get("schema_version") == "project-om-water-source-trust-authority-v3", "unknown trust authority")
    target_revision, target_tree = _bind_repository(root, authority, target_authority)
    _require(_tracked_blob(root, target_revision, AUTHORITY_PATH) == AUTHORITY_BLOB_SHA1, "trust authority is not bound to the target commit")
    _require(_committed_bytes(root, target_revision, AUTHORITY_PATH) == authority_bytes, "working authority differs from target commit")

    basis_revision = authority.get("basis_revision")
    basis_tree = authority.get("basis_tree")
    source_revision = authority.get("source_body_revision")
    source_tree = authority.get("source_body_tree")
    _require(SHA1_PATTERN.fullmatch(str(basis_revision)) is not None, "invalid authoritative basis revision")
    _require(SHA1_PATTERN.fullmatch(str(basis_tree)) is not None, "invalid authoritative basis tree")
    _require(SHA1_PATTERN.fullmatch(str(source_revision)) is not None, "invalid authoritative source revision")
    _require(SHA1_PATTERN.fullmatch(str(source_tree)) is not None, "invalid authoritative source tree")
    _commit_tree(root, str(basis_revision), str(basis_tree))
    _commit_tree(root, str(source_revision), str(source_tree))

    package_path = authority.get("package_path")
    _require(package_path == "research/evidence/water/v2/source-package.json", "unexpected authoritative package path")
    stored_path = root / package_path
    _require(stored_path.is_file(), "authoritative package is missing")
    stored_bytes = stored_path.read_bytes()
    _require(sha256(stored_bytes).hexdigest() == authority.get("package_sha256"), "authoritative package bytes changed")
    _require(_git_blob_sha1(stored_bytes) == authority.get("package_blob_sha1"), "authoritative package blob changed")
    _require(_tracked_blob(root, target_revision, package_path) == authority.get("package_blob_sha1"), "package is not bound to the target commit")
    _require(_committed_bytes(root, target_revision, package_path) == stored_bytes, "working package differs from target commit")
    stored_package = _load_json_without_duplicate_members(stored_bytes, "authoritative package")
    return authority, stored_package, target_revision, target_tree


def _finite_decimal(value: Any, field: str) -> Decimal:
    _require(isinstance(value, str) and value.strip() == value and value, f"{field} must be a decimal string")
    try:
        parsed = Decimal(value)
    except InvalidOperation as exc:
        raise WaterSourcePackageError(f"{field} must be decimal") from exc
    _require(parsed.is_finite(), f"{field} must be finite")
    return parsed


def _parse_date(value: Any, field: str) -> datetime:
    _require(isinstance(value, str), f"{field} must be an ISO date")
    try:
        parsed = datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    except ValueError as exc:
        raise WaterSourcePackageError(f"{field} must be a calendar-valid ISO date") from exc
    return parsed


def _safe_body_path(root: Path, value: str) -> Path:
    _require(isinstance(value, str) and value.startswith("research/evidence/water/v2/bodies/"), "body path escapes versioned package")
    pure = PurePosixPath(value)
    _require(not pure.is_absolute() and ".." not in pure.parts, "unsafe body path")
    candidate = root / pure
    _require(candidate.is_file(), f"missing body: {value}")
    return candidate


def _validate_package_with_loaded_authority(
    package: Mapping[str, Any],
    *,
    repository_root: Path,
    target_authority: TargetAuthority,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Authenticate bytes and validate the complete claim/source graph."""

    _require(isinstance(target_authority, TargetAuthority), "external target authority is required")
    authority, stored_package, target_revision, target_tree = _load_authority(repository_root, target_authority)
    _require(package == stored_package, "caller package differs from repository-backed authority")
    _require(package.get("schema_version") == "project-om-water-source-package-v2.0.0", "unknown schema version")
    _require(package.get("repository") == "dev091/Project-Om", "repository authority mismatch")
    _require(package.get("basis_revision") == authority.get("basis_revision"), "basis revision is not authoritative")
    _require(package.get("basis_tree") == authority.get("basis_tree"), "basis tree is not authoritative")
    body_revision = str(package.get("source_body_revision", ""))
    _require(body_revision == authority.get("source_body_revision"), "source body revision is not authoritative")
    cutoff = _parse_utc(package.get("retrieval_cutoff"), "retrieval_cutoff")
    observed_now = now or datetime.now(timezone.utc)
    _require(cutoff <= observed_now, "retrieval cutoff is in the future")

    sources = _index(package.get("sources", []), "source_id", "SRC")
    claims = _index(package.get("claims", []), "claim_id", "CLM")
    supports = _index(package.get("supports", []), "support_id", "SUP")
    assumptions = _index(package.get("assumptions", []), "assumption_id", "ASM")
    contradictions = _index(package.get("contradictions", []), "contradiction_id", "CTR")
    _require(sources and claims and supports and assumptions and contradictions, "evidence graph sections must be nonempty")

    retrieved = 0
    unavailable = 0
    live_identity_keys: set[str] = set()
    live_locators: set[str] = set()
    live_body_blobs: set[str] = set()
    source_authority = authority.get("sources")
    _require(isinstance(source_authority, Mapping), "missing source authority records")
    expected_live_ids = set(source_authority)
    for source_id, source in sources.items():
        locator = source.get("canonical_locator")
        parsed_locator = urlsplit(locator) if isinstance(locator, str) else None
        _require(parsed_locator is not None and parsed_locator.scheme == "https" and parsed_locator.netloc, f"invalid canonical locator for {source_id}")
        retrieval = source.get("retrieval")
        _require(isinstance(retrieval, Mapping), f"missing retrieval record for {source_id}")
        status = retrieval.get("status")
        if status == "RETRIEVED_IMMUTABLE":
            retrieved += 1
            expected = source_authority.get(source_id)
            _require(isinstance(expected, Mapping), f"source is absent from repository authority: {source_id}")
            _require(source.get("identity_key") == expected.get("identity_key"), "source identity does not match authority")
            _require(source.get("source_kind") == expected.get("source_kind"), "source kind does not match authority")
            _require(source.get("evidence_grade") == expected.get("evidence_grade"), "source grade does not match authority")
            _require(parsed_locator.hostname == expected.get("canonical_host"), "canonical source host is not authoritative")
            _require(parsed_locator.path == expected.get("canonical_path"), "canonical source path is not authoritative")
            _require(parsed_locator.query == expected.get("canonical_query"), "canonical source query is not authoritative")
            _require(retrieval.get("retrieval_authenticated") is True, "retrieved body must authenticate")
            retrieved_at = _parse_utc(retrieval.get("retrieved_at"), "retrieved_at")
            _require(retrieved_at <= cutoff and retrieved_at <= observed_now, "retrieval time is in the future")
            _require(retrieval.get("http_method") == "GET" and retrieval.get("http_status") == 200, "retrieval response is not a successful GET")
            _require(retrieval.get("media_type") == expected.get("media_type"), "media type is not authoritative")
            identity_key = source.get("identity_key")
            _require(isinstance(identity_key, str) and identity_key, "missing source identity key")
            _require(identity_key not in live_identity_keys and locator not in live_locators, "source alias or duplicate live authority")
            live_identity_keys.add(identity_key)
            live_locators.add(locator)
            path = _safe_body_path(repository_root, retrieval.get("repository_path"))
            payload = path.read_bytes()
            magic = expected.get("body_magic")
            _require(isinstance(magic, str) and payload.startswith(magic.encode("ascii")), "body signature does not match media type")
            _require(retrieval.get("repository_path") == expected.get("repository_path"), "body path does not match authority")
            _require(retrieval.get("response_bytes") == len(payload), "changed response byte count")
            _require(retrieval.get("response_bytes") == expected.get("response_bytes"), "response byte count is not authoritative")
            _require(SHA256_PATTERN.fullmatch(str(retrieval.get("response_sha256", ""))) is not None and retrieval["response_sha256"] == sha256(payload).hexdigest(), "changed response SHA-256")
            _require(retrieval.get("response_sha256") == expected.get("response_sha256"), "response digest is not authoritative")
            _require(SHA1_PATTERN.fullmatch(str(retrieval.get("repository_blob_sha1", ""))) is not None and retrieval["repository_blob_sha1"] == _git_blob_sha1(payload), "changed repository blob identity")
            _require(retrieval.get("repository_blob_sha1") == expected.get("repository_blob_sha1"), "repository blob is not authoritative")
            _require(_tracked_blob(repository_root, body_revision, retrieval["repository_path"]) == expected.get("repository_blob_sha1"), "body path is not bound to the source revision")
            _require(_committed_bytes(repository_root, body_revision, retrieval["repository_path"]) == payload, "working body differs from immutable source revision")
            _require(retrieval["repository_blob_sha1"] not in live_body_blobs, "same body cannot become independent corroboration")
            live_body_blobs.add(retrieval["repository_blob_sha1"])
            _require(retrieval.get("repository_revision") == body_revision, "source revision is not the immutable body revision")
            expected_locator = f"https://github.com/{package['repository']}/blob/{body_revision}/{retrieval['repository_path']}"
            _require(retrieval.get("repository_locator") == expected_locator, "repository locator does not bind revision and path")
        elif status == "EXPLICITLY_UNAVAILABLE":
            unavailable += 1
            _require(retrieval.get("retrieval_authenticated") is False, "unavailable body cannot authenticate")
            _require(set(retrieval) == {"status", "accessed_date", "reason", "retrieval_authenticated"}, "unavailable body must not carry byte authority")
            accessed = retrieval.get("accessed_date")
            accessed_at = _parse_date(accessed, "accessed_date")
            _require(accessed_at <= cutoff and accessed_at <= observed_now, "historical access date is in the future")
            _require(isinstance(retrieval.get("reason"), str) and retrieval["reason"].strip(), "unavailable body needs a reason")
            historical_of = source.get("historical_record_of")
            expected_historical = authority.get("historical_bindings", {}).get(source_id)
            _require(historical_of == expected_historical, "historical identity is misbound")
            _require(historical_of in sources and sources[historical_of]["retrieval"]["status"] == "RETRIEVED_IMMUTABLE", "historical record must name its later retrieved identity")
            _require(source.get("support_ids") == [], "unavailable body cannot support a claim")
        else:
            raise WaterSourcePackageError(f"unknown retrieval status for {source_id}")
    _require({source_id for source_id, source in sources.items() if source["retrieval"]["status"] == "RETRIEVED_IMMUTABLE"} == expected_live_ids, "authoritative live-source inventory changed")

    source_support_backlinks = {source_id: set(source.get("support_ids", [])) for source_id, source in sources.items()}
    claim_support_backlinks = {claim_id: set(claim.get("support_ids", [])) for claim_id, claim in claims.items()}
    supports_by_claim: dict[str, list[Mapping[str, Any]]] = {claim_id: [] for claim_id in claims}
    for support_id, support in supports.items():
        claim_id = support.get("claim_id")
        source_id = support.get("source_id")
        _require(claim_id in claims and source_id in sources, "dangling support edge")
        _require(support_id in claim_support_backlinks[claim_id] and support_id in source_support_backlinks[source_id], "support edge is not bidirectional")
        _require(sources[source_id]["retrieval"]["status"] == "RETRIEVED_IMMUTABLE", "unavailable source cannot support a claim")
        supports_by_claim[claim_id].append(support)
    for claim_id, claim in claims.items():
        _require(claim_support_backlinks[claim_id] and claim_support_backlinks[claim_id] == {item["support_id"] for item in supports_by_claim[claim_id]}, f"claim support graph incomplete: {claim_id}")
        _require(len({item["source_id"] for item in supports_by_claim[claim_id]}) == len(supports_by_claim[claim_id]), "same source repeated for one claim")
        claim_authority = authority.get("claim_contract", {}).get(claim_id)
        _require(isinstance(claim_authority, Mapping), f"claim is absent from repository authority: {claim_id}")
        _require(claim.get("evidence_grade") == claim_authority.get("evidence_grade"), "claim grade escalation")
        _require(claim.get("support_ids") == claim_authority.get("support_ids"), "claim support authority changed")
        _require(claim.get("assumption_ids") == claim_authority.get("assumption_ids"), "mandatory claim assumptions changed")
        _require(claim.get("contradiction_ids") == claim_authority.get("contradiction_ids"), "mandatory claim contradictions changed")
        _require(claim.get("quantities") == claim_authority.get("quantities"), "claim quantities differ from authenticated transcription")
        quantities = claim.get("quantities")
        _require(isinstance(quantities, list) and quantities, "claim requires typed quantities")
        for quantity in quantities:
            _require(isinstance(quantity, Mapping), "quantity must be an object")
            _require(isinstance(quantity.get("name"), str) and quantity["name"], "quantity name missing")
            _require(isinstance(quantity.get("unit"), str) and quantity["unit"], "quantity unit missing")
            _finite_decimal(quantity.get("value"), "quantity value")
            if "standard_uncertainty" in quantity:
                _require(_finite_decimal(quantity["standard_uncertainty"], "standard uncertainty") >= 0, "standard uncertainty must be nonnegative")
        statement = str(claim.get("statement", "")).lower()
        _require(not any(pattern in statement for pattern in FORBIDDEN_CLAIM_PATTERNS), "forbidden capability/process claim")
        _require(claim.get("falsification_conditions"), "claim lacks falsification conditions")
        for assumption_id in claim.get("assumption_ids", []):
            _require(assumption_id in assumptions and claim_id in assumptions[assumption_id].get("claim_ids", []), "assumption edge is not bidirectional")
        for contradiction_id in claim.get("contradiction_ids", []):
            _require(contradiction_id in contradictions and claim_id in contradictions[contradiction_id].get("claim_ids", []), "contradiction edge is not bidirectional")
        for support in supports_by_claim[claim_id]:
            expected_scope = authority.get("support_scopes", {}).get(support.get("support_id"))
            _require(support.get("scope") == expected_scope, "support scope differs from authority")
            _require(support.get("independently_corroborated") is False, "independent corroboration is not established")
            if support.get("independently_corroborated") is True:
                identities = {sources[item["source_id"]]["identity_key"] for item in supports_by_claim[claim_id]}
                locators = {sources[item["source_id"]]["canonical_locator"] for item in supports_by_claim[claim_id]}
                _require(len(identities) >= 2 and len(locators) >= 2, "same-source corroboration cannot be independent")

    primary_claim = claims.get("CLM:WATER:ROSSINI-1931:SIGN-PHASE-SCALE:v2")
    _require(primary_claim is not None, "missing bounded primary-calorimetry claim")
    primary_text = primary_claim["statement"].lower()
    _require(all(token in primary_text for token in ("liquid water", "approximately 285.9", "25 degrees c", "1 atmosphere")), "primary claim lost sign/phase/scale boundary")
    _require("exact modern" not in primary_text and "1 bar" not in primary_text, "primary report cannot establish exact modern value")
    primary_support = supports["SUP:WATER:NIST-JRES:ROSSINI-1931:20260912"]
    _require("never the exact modern evaluated value" in primary_support.get("scope", ""), "primary support scope is overclaimed")

    for assumption_id, assumption in assumptions.items():
        for claim_id in assumption.get("claim_ids", []):
            _require(claim_id in claims and assumption_id in claims[claim_id].get("assumption_ids", []), "assumption backlink is not bidirectional")
    for contradiction_id, contradiction in contradictions.items():
        for claim_id in contradiction.get("claim_ids", []):
            _require(claim_id in claims and contradiction_id in claims[claim_id].get("contradiction_ids", []), "contradiction backlink is not bidirectional")
        for source_id in contradiction.get("source_ids", []):
            _require(source_id in sources, "contradiction references unknown source")

    _require(package.get("explicit_nonclaims") == authority.get("required_explicit_nonclaims"), "mandatory explicit nonclaims changed")

    return {
        "package_id": package["package_id"],
        "sources": len(sources),
        "retrieved_sources": retrieved,
        "explicitly_unavailable_sources": unavailable,
        "claims": len(claims),
        "supports": len(supports),
        "assumptions": len(assumptions),
        "contradictions": len(contradictions),
        "authenticated": True,
        "target_revision": target_revision,
        "target_tree": target_tree,
        "target_authority_revision": target_authority.authority_repository_revision,
        "target_authority_tree": target_authority.authority_repository_tree,
        "target_authority_path": target_authority.authority_path,
        "target_authority_blob_sha1": target_authority.authority_blob_sha1,
        "target_authority_sha256": target_authority.authority_bytes_sha256,
        "target_authority_operations_checkpoint": target_authority.operations_checkpoint,
        "target_authority_review_result_revision": target_authority.review_result_revision,
        "target_authority_review_result_path": target_authority.review_result_path,
        "target_authority_review_result_blob": target_authority.review_result_blob,
        "scientific_truth_certified": False,
        "physical_capability_certified": False,
    }


def validate_package(
    package: Mapping[str, Any],
    *,
    repository_root: Path,
    authority_repository_root: Path,
    authority_repository_revision: str,
    authority_repository_tree: str,
    authority_path: str,
    authority_blob_sha1: str,
    authority_bytes_sha256: str,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Load immutable authority bytes, then validate the source package.

    This is the public validation boundary.  It deliberately accepts only the
    raw, immutable Git and byte identities needed by ``load_target_authority``;
    a caller-constructed :class:`TargetAuthority` can never be supplied as
    authentication evidence.
    """

    target_authority = load_target_authority(
        authority_repository_root=authority_repository_root,
        authority_repository_revision=authority_repository_revision,
        authority_repository_tree=authority_repository_tree,
        authority_path=authority_path,
        authority_blob_sha1=authority_blob_sha1,
        authority_bytes_sha256=authority_bytes_sha256,
    )
    return _validate_package_with_loaded_authority(
        package,
        repository_root=repository_root,
        target_authority=target_authority,
        now=now,
    )


def load_and_validate(
    path: Path = DEFAULT_PACKAGE,
    *,
    repository_root: Path | None = None,
    authority_repository_root: Path,
    authority_repository_revision: str,
    authority_repository_tree: str,
    authority_path: str,
    authority_blob_sha1: str,
    authority_bytes_sha256: str,
) -> dict[str, Any]:
    package = _load_json_without_duplicate_members(path.read_bytes(), "package")
    root = repository_root or path.resolve().parents[4]
    return validate_package(
        package,
        repository_root=root,
        authority_repository_root=authority_repository_root,
        authority_repository_revision=authority_repository_revision,
        authority_repository_tree=authority_repository_tree,
        authority_path=authority_path,
        authority_blob_sha1=authority_blob_sha1,
        authority_bytes_sha256=authority_bytes_sha256,
    )


if __name__ == "__main__":
    raise SystemExit("load a pinned operations target authority before validation")
