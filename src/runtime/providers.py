"""Inference provider registry separating local execution from external services.

Project Om is local-first. Nothing here reaches the network, activates a paid
service, or reads a credential. A provider that would require either is
declared but reported UNPROVISIONED, so a caller can see that it exists and
that it is not usable, rather than discovering it through a runtime failure or
silently falling back to a different provider than the one it asked for.

The distinction that matters for evidence records is `locality`:

    LOCAL     runs entirely on this machine; reproducible offline
    EXTERNAL  would call a third-party service; never usable without explicit
              operator provisioning

`resolve()` never promotes EXTERNAL to usable on its own, and never silently
substitutes one provider for another. A caller asking for an unprovisioned
provider gets a ProviderUnavailable naming what is missing.
"""

from __future__ import annotations

import os
import pathlib
import platform
import re
import shutil
import sys
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Locality(str, Enum):
    LOCAL = "local"
    EXTERNAL = "external"


class Status(str, Enum):
    AVAILABLE = "available"
    UNPROVISIONED = "unprovisioned"


class ProviderUnavailable(RuntimeError):
    """Raised instead of falling back to a provider the caller did not ask for."""


# One path segment of an ollama model reference: no separators, and never
# `.` or `..`, because the first character must be alphanumeric.
_SEGMENT = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def _ollama_store() -> pathlib.Path:
    """Where ollama keeps pulled models: `OLLAMA_MODELS`, else `~/.ollama/models`."""
    configured = os.environ.get("OLLAMA_MODELS")
    if configured:
        return pathlib.Path(configured)
    return pathlib.Path.home() / ".ollama" / "models"


def _manifest_path(reference: str) -> pathlib.Path | None:
    """Map `[host/][namespace/]name[:tag]` to its manifest file, or None if invalid.

    Defaults match ollama's: host `registry.ollama.ai`, namespace `library`,
    tag `latest`. Every segment is validated, so a name taken from the
    environment can never address a file outside the store.
    """
    name_part, _, tag = reference.partition(":")
    tag = tag or "latest"
    parts = name_part.split("/")
    if len(parts) == 1:
        parts = ["registry.ollama.ai", "library", *parts]
    elif len(parts) == 2:
        parts = ["registry.ollama.ai", *parts]
    # `_SEGMENT` requires an alphanumeric first character, so `.` and `..`
    # can never be a segment; no separate `..` check is needed.
    if len(parts) != 3 or not all(_SEGMENT.match(p) for p in (*parts, tag)):
        return None
    return _ollama_store().joinpath("manifests", *parts, tag)


def _model_problem(model_env: str) -> str | None:
    """What stops the model named in `model_env` being used, or None if nothing."""
    reference = os.environ.get(model_env, "").strip()
    if not reference:
        return f"{model_env} (no local model named)"
    manifest = _manifest_path(reference)
    if manifest is None:
        return f"{model_env}={reference!r} (invalid model reference)"
    if not manifest.is_file():
        return f"model {reference!r} (not pulled into the local store)"
    return None


@dataclass(frozen=True)
class Provider:
    name: str
    locality: Locality
    summary: str
    # Environment variables that must be set for an EXTERNAL provider to be
    # usable. Their presence is checked; their values are never read or logged.
    required_env: tuple[str, ...] = ()
    # Executables that must be on PATH for a LOCAL provider to be usable.
    required_binaries: tuple[str, ...] = ()
    # For a LOCAL model provider: the environment variable in which an operator
    # names the model to use. A backend binary with no model in it is not a
    # provisioned provider, so when this is set the named model's manifest
    # must also be present in the local store. Read from disk; nothing is run.
    model_env: str | None = None
    notes: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        # An EXTERNAL provider that requires nothing is AVAILABLE the moment it is
        # declared, with no operator action, and smoke's refusal check skips
        # anything already AVAILABLE. Refuse the combination at declaration.
        if self.locality is Locality.EXTERNAL and not (self.required_env or self.required_binaries):
            raise ValueError(
                f"external provider {self.name!r} declares no requirement; "
                "it would report available without any provisioning"
            )

    def missing(self) -> list[str]:
        absent = [name for name in self.required_env if not os.environ.get(name)]
        absent += [
            f"{binary} (not on PATH)"
            for binary in self.required_binaries
            if shutil.which(binary) is None
        ]
        if self.model_env is not None:
            problem = _model_problem(self.model_env)
            if problem is not None:
                absent.append(problem)
        return absent

    def status(self) -> Status:
        return Status.UNPROVISIONED if self.missing() else Status.AVAILABLE

    def describe(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "locality": self.locality.value,
            "status": self.status().value,
            "summary": self.summary,
            "missing": self.missing(),
            "notes": list(self.notes),
        }


# The deterministic in-process provider. It performs no inference: it is the
# backend the council's own numerical and contract work runs against, and the
# one the smoke test exercises, so a local checkout is verifiable with no
# account, key or network.
DETERMINISTIC_LOCAL = Provider(
    name="deterministic-local",
    locality=Locality.LOCAL,
    summary="In-process deterministic evaluation; no model inference, no network.",
    notes=(
        "Runs the research kernel, benchmarks and evaluator.",
        "Reproducible offline; used for every stored-manifest comparison.",
    ),
)

# Declared so that a record can name it and so `om providers` shows why it is
# not usable. Marking it UNPROVISIONED is the honest state until an operator
# provisions it deliberately.
JEV_STRUCTURED_DECISION = Provider(
    name="jev-structured-decision",
    locality=Locality.EXTERNAL,
    summary="TypeSafe AI Jev; optional structured/typed decision component.",
    required_env=("OM_JEV_API_KEY", "OM_JEV_BASE_URL"),
    notes=(
        "Candidate for routing and stopping decisions only, never for research "
        "reasoning or code generation.",
        "Paid early-access API. Not provisioned by this repository. Offline "
        "adapter tests exist; live behaviour is UNVERIFIED.",
        "Blocked by policy, not by absence: this project takes no paid "
        "service and makes no credential change. Provisioning it is an "
        "operator decision made outside this repository, and a record "
        "produced through it would have to say so.",
    ),
)

# Nous Research Hermes Agent: MIT-licensed, Python, runs against a local
# inference backend. It is LOCAL because it needs a binary on this machine and
# no credential anywhere -- the difference from Jev is not a preference, it is
# what the local-first constraint is about.
#
# Declared, not provisioned. Provisioned means three things at once: the
# `ollama` binary on PATH, a model named in OM_HERMES_MODEL, and that model's
# manifest present in the local store. The binary alone was once read as
# AVAILABLE -- on the owner's machine, ollama was installed with zero models
# pulled and `resolve("hermes-agent")` returned it. Saying what is missing in
# the registry is more useful than a provider that appears available and
# fails at the call site.
HERMES_AGENT = Provider(
    name="hermes-agent",
    locality=Locality.LOCAL,
    summary="Nous Research Hermes Agent against a local inference backend.",
    required_binaries=("ollama",),
    model_env="OM_HERMES_MODEL",
    notes=(
        "MIT licensed, open weights, zero API cost. Backends: ollama, vLLM or "
        "llama.cpp; the OpenAI-compatible endpoint is http://localhost:11434/v1, "
        "not the bare port.",
        "Permitted role: proposing evidence records for the index, under "
        "review. Never the autonomous cycle, which claims no model in its "
        "path, and never research reasoning presented as a finding.",
        "Provisioned only when ollama is on PATH, OM_HERMES_MODEL names a "
        "model, and that model has been pulled. The Linux CI container has "
        "none of the three. Its absence never blocks the kernel, benchmarks "
        "or evaluator.",
    ),
)

LOCAL_LLM_RUNTIME = Provider(
    name="local-llm-runtime",
    locality=Locality.LOCAL,
    summary="Operator-supplied local inference server on this machine.",
    required_binaries=("ollama",),
    model_env="OM_LOCAL_LLM_MODEL",
    notes=(
        "Optional. Absent by default; its absence never blocks the kernel, "
        "benchmarks or evaluator.",
    ),
)

_REGISTRY: dict[str, Provider] = {
    provider.name: provider
    for provider in (
        DETERMINISTIC_LOCAL,
        HERMES_AGENT,
        JEV_STRUCTURED_DECISION,
        LOCAL_LLM_RUNTIME,
    )
}

DEFAULT_PROVIDER = DETERMINISTIC_LOCAL.name


def registry() -> dict[str, Provider]:
    return dict(_REGISTRY)


def resolve(name: str | None = None) -> Provider:
    """Return the named provider, or raise naming exactly what is missing.

    Never substitutes another provider. An unknown name and an unprovisioned
    provider are both errors, because silently continuing on a different
    backend would make any evidence record produced downstream untrue.
    """
    # `or` would coalesce on falsiness: an empty string is a value the caller
    # supplied, not an omission, and silently swapping it for the default is
    # exactly the substitution this function exists to prevent.
    requested = DEFAULT_PROVIDER if name is None else name
    provider = _REGISTRY.get(requested)
    if provider is None:
        known = ", ".join(sorted(_REGISTRY))
        raise ProviderUnavailable(f"unknown provider {requested!r}; known: {known}")
    missing = provider.missing()
    if missing:
        raise ProviderUnavailable(
            f"provider {requested!r} is unprovisioned; missing: {', '.join(missing)}. "
            "Provision it deliberately or select a local provider; no fallback is applied."
        )
    return provider


def environment_report() -> dict[str, Any]:
    """A record of what this machine actually is, for provenance."""
    return {
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "executable": sys.executable,
        "default_provider": DEFAULT_PROVIDER,
        "providers": [provider.describe() for provider in _REGISTRY.values()],
    }
