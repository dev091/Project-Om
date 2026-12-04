"""Fail-closed validator for the versioned safe-water source package."""

from __future__ import annotations

import copy
from datetime import datetime, timezone
from hashlib import sha1, sha256
import json
from pathlib import Path, PurePosixPath
import re
from typing import Any, Mapping
from urllib.parse import urlsplit


PACKAGE_DIR = Path(__file__).resolve().parent
DEFAULT_PACKAGE = PACKAGE_DIR / "source-package.json"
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


class WaterSourcePackageError(ValueError):
    """The source package is incomplete, inconsistent, or unauthenticated."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise WaterSourcePackageError(message)


def _index(items: list[Mapping[str, Any]], field: str, prefix: str) -> dict[str, Mapping[str, Any]]:
    result: dict[str, Mapping[str, Any]] = {}
    for item in items:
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


def _safe_body_path(root: Path, value: str) -> Path:
    _require(isinstance(value, str) and value.startswith("research/evidence/water/v2/bodies/"), "body path escapes versioned package")
    pure = PurePosixPath(value)
    _require(not pure.is_absolute() and ".." not in pure.parts, "unsafe body path")
    candidate = root / pure
    _require(candidate.is_file(), f"missing body: {value}")
    return candidate


def validate_package(package: Mapping[str, Any], *, repository_root: Path, now: datetime | None = None) -> dict[str, Any]:
    """Authenticate bytes and validate the complete claim/source graph."""

    _require(package.get("schema_version") == "project-om-water-source-package-v2.0.0", "unknown schema version")
    _require(package.get("repository") == "dev091/Project-Om", "repository authority mismatch")
    _require(SHA1_PATTERN.fullmatch(str(package.get("basis_revision", ""))) is not None, "invalid basis revision")
    _require(SHA1_PATTERN.fullmatch(str(package.get("basis_tree", ""))) is not None, "invalid basis tree")
    body_revision = str(package.get("source_body_revision", ""))
    _require(SHA1_PATTERN.fullmatch(body_revision) is not None, "invalid source body revision")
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
    for source_id, source in sources.items():
        locator = source.get("canonical_locator")
        parsed_locator = urlsplit(locator) if isinstance(locator, str) else None
        _require(parsed_locator is not None and parsed_locator.scheme == "https" and parsed_locator.netloc, f"invalid canonical locator for {source_id}")
        retrieval = source.get("retrieval")
        _require(isinstance(retrieval, Mapping), f"missing retrieval record for {source_id}")
        status = retrieval.get("status")
        if status == "RETRIEVED_IMMUTABLE":
            retrieved += 1
            _require(retrieval.get("retrieval_authenticated") is True, "retrieved body must authenticate")
            retrieved_at = _parse_utc(retrieval.get("retrieved_at"), "retrieved_at")
            _require(retrieved_at <= cutoff and retrieved_at <= observed_now, "retrieval time is in the future")
            _require(retrieval.get("http_method") == "GET" and retrieval.get("http_status") == 200, "retrieval response is not a successful GET")
            _require(isinstance(retrieval.get("media_type"), str) and "/" in retrieval["media_type"], "invalid media type")
            identity_key = source.get("identity_key")
            _require(isinstance(identity_key, str) and identity_key, "missing source identity key")
            _require(identity_key not in live_identity_keys and locator not in live_locators, "source alias or duplicate live authority")
            live_identity_keys.add(identity_key)
            live_locators.add(locator)
            path = _safe_body_path(repository_root, retrieval.get("repository_path"))
            payload = path.read_bytes()
            _require(retrieval.get("response_bytes") == len(payload), "changed response byte count")
            _require(SHA256_PATTERN.fullmatch(str(retrieval.get("response_sha256", ""))) is not None and retrieval["response_sha256"] == sha256(payload).hexdigest(), "changed response SHA-256")
            _require(SHA1_PATTERN.fullmatch(str(retrieval.get("repository_blob_sha1", ""))) is not None and retrieval["repository_blob_sha1"] == _git_blob_sha1(payload), "changed repository blob identity")
            _require(retrieval.get("repository_revision") == body_revision, "source revision is not the immutable body revision")
            expected_locator = f"https://github.com/{package['repository']}/blob/{body_revision}/{retrieval['repository_path']}"
            _require(retrieval.get("repository_locator") == expected_locator, "repository locator does not bind revision and path")
        elif status == "EXPLICITLY_UNAVAILABLE":
            unavailable += 1
            _require(retrieval.get("retrieval_authenticated") is False, "unavailable body cannot authenticate")
            _require(set(retrieval) == {"status", "accessed_date", "reason", "retrieval_authenticated"}, "unavailable body must not carry byte authority")
            accessed = retrieval.get("accessed_date")
            _require(isinstance(accessed, str) and len(accessed) == 10, "unavailable body needs historical access date")
            _require(isinstance(retrieval.get("reason"), str) and retrieval["reason"].strip(), "unavailable body needs a reason")
            historical_of = source.get("historical_record_of")
            _require(historical_of in sources and sources[historical_of]["retrieval"]["status"] == "RETRIEVED_IMMUTABLE", "historical record must name its later retrieved identity")
            _require(source.get("support_ids") == [], "unavailable body cannot support a claim")
        else:
            raise WaterSourcePackageError(f"unknown retrieval status for {source_id}")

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
        statement = str(claim.get("statement", "")).lower()
        _require(not any(pattern in statement for pattern in FORBIDDEN_CLAIM_PATTERNS), "forbidden capability/process claim")
        _require(claim.get("falsification_conditions"), "claim lacks falsification conditions")
        for assumption_id in claim.get("assumption_ids", []):
            _require(assumption_id in assumptions and claim_id in assumptions[assumption_id].get("claim_ids", []), "assumption edge is not bidirectional")
        for contradiction_id in claim.get("contradiction_ids", []):
            _require(contradiction_id in contradictions and claim_id in contradictions[contradiction_id].get("claim_ids", []), "contradiction edge is not bidirectional")
        for support in supports_by_claim[claim_id]:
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
        "scientific_truth_certified": False,
        "physical_capability_certified": False,
    }


def load_and_validate(path: Path = DEFAULT_PACKAGE, *, repository_root: Path | None = None) -> dict[str, Any]:
    package = json.loads(path.read_text(encoding="utf-8"))
    root = repository_root or path.resolve().parents[4]
    return validate_package(package, repository_root=root)


if __name__ == "__main__":
    print(json.dumps(load_and_validate(), indent=2, sort_keys=True))
