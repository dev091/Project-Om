"""Structural identifier grammar shared by the Council evidence layer.

The grammar is deliberately identical to the Phase 1 ledger identifiers in
``src/brahma/schemas.py`` (R3) and the resource identifiers in
``src/brahma/resources.py`` (R5)::

    <PREFIX>:<SEGMENT>[:<SEGMENT>...]:v<N>

``ASM``/``CTR``/``CLM``/``SRC`` carry exactly the meaning R3 gives them. This
module does not import, re-register, or shadow R3's ``ID_PREFIXES``; it states
the same rules so the two validators accept and reject the same strings.
``tests/test_evidence_wiring.py`` pins that agreement on a shared corpus
whenever the R3 validator is importable, so the two copies cannot drift apart
unnoticed.

**An identifier is a label, not a fact.** Parsing ``SRC:WAT:PNA:PERIODIC:v1``
proves only that the string is well formed. It does not prove the source
exists, that anyone retrieved it, that its bytes were hashed, or that the
publisher was authenticated. What is known about a source is carried by
:class:`src.council.evidence.SourceAttestation`, never by the shape of its id.
"""

from __future__ import annotations

from hashlib import sha256
import re
from typing import Any


COUNCIL_ID_PREFIXES = ("ASM", "CTR", "CLM", "SRC")
DERIVED_ID_NAMESPACE = "AUTO"

MAX_ID_LENGTH = 256
_ID_SEGMENT = r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?"
_ID_VERSION = r"v[1-9][0-9]*"
_IDENTIFIER = re.compile(
    rf"(?P<prefix>[A-Z]{{3}}):(?:{_ID_SEGMENT}:)+(?P<version>{_ID_VERSION})"
)


def parse_identifier(value: Any, prefix: str, field_name: str = "identifier") -> str:
    """Validate an identifier structurally and return it normalized.

    Raises ``ValueError`` unless ``value`` carries the requested prefix, at
    least one namespace segment, and a mandatory ``v<N>`` version suffix.
    """
    if prefix not in COUNCIL_ID_PREFIXES:
        raise ValueError(f"unknown identifier prefix {prefix!r}")
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string, got {type(value).__name__}")
    normalized = value.strip()
    if len(normalized) > MAX_ID_LENGTH:
        raise ValueError(f"{field_name} must be at most {MAX_ID_LENGTH} characters")
    match = _IDENTIFIER.fullmatch(normalized)
    if match is None:
        raise ValueError(
            f"{field_name} must match {prefix}:<SEGMENT>[:<SEGMENT>...]:v<N>; got {value!r}"
        )
    if match.group("prefix") != prefix:
        raise ValueError(
            f"{field_name} must use the {prefix}: prefix; got {match.group('prefix')!r}"
        )
    return normalized


def identifier_tuple(values: Any, prefix: str, field_name: str) -> tuple[str, ...]:
    """Validate a sequence of identifiers, rejecting bare strings and duplicates.

    A bare string is rejected rather than iterated: silently treating
    ``"SRC:A:v1"`` as a sequence of characters, or as a one-element sequence,
    would let a caller's mistake read as a citation it never wrote.
    """
    if isinstance(values, (str, bytes, bytearray)):
        raise ValueError(
            f"{field_name} must be a sequence of identifiers, not a bare string"
        )
    try:
        items = list(values)
    except TypeError as exc:
        raise ValueError(f"{field_name} must be an iterable of identifiers") from exc
    normalized = tuple(parse_identifier(item, prefix, field_name) for item in items)
    if len(set(normalized)) != len(normalized):
        raise ValueError(f"{field_name} contains duplicate identifiers")
    return normalized


def derived_identifier(prefix: str, *parts: str) -> str:
    """Derive a deterministic identifier for a record that declares none.

    The ``AUTO`` namespace keeps derived identities visibly distinct from
    curated ones, so an uncurated record can never be mistaken for a registered
    ledger entry. This matches R3's derivation exactly.
    """
    if prefix not in COUNCIL_ID_PREFIXES:
        raise ValueError(f"unknown identifier prefix {prefix!r}")
    digest = sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}:{DERIVED_ID_NAMESPACE}:{digest}:v1"


def is_derived(identifier: str, prefix: str) -> bool:
    """True when ``identifier`` was derived rather than curated."""
    return identifier.startswith(f"{prefix}:{DERIVED_ID_NAMESPACE}:")
