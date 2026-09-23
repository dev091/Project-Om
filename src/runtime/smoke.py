"""Local smoke test: proves a fresh checkout runs offline, and says what ran.

Exit status is the contract: 0 only if every required check passed. Nothing
here reaches the network or needs a credential, so a failure means the local
stack is genuinely broken rather than unprovisioned.

Run via `make smoke`, or directly:

    python -m src.runtime.smoke            # human-readable
    python -m src.runtime.smoke --json     # machine-readable receipt
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import time
from pathlib import Path
from typing import Any, Callable

from src.runtime import providers

RECORDED_WATER = Path("research/cycles/2026-09-10-water-reference-output.json")
ENVIRONMENT_LOCK = Path("validation/cycle296-environment-lock.json")


class CheckFailed(AssertionError):
    pass


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise CheckFailed(message)


def check_default_provider_is_local() -> dict[str, Any]:
    provider = providers.resolve()
    _require(
        provider.locality is providers.Locality.LOCAL,
        f"default provider {provider.name!r} is not local",
    )
    return {"provider": provider.name, "locality": provider.locality.value}


def check_external_providers_do_not_silently_resolve() -> dict[str, Any]:
    """An unprovisioned external provider must raise, never fall back."""
    external = [
        provider
        for provider in providers.registry().values()
        if provider.locality is providers.Locality.EXTERNAL
    ]
    _require(bool(external), "no external provider declared; registry looks wrong")
    refused = []
    for provider in external:
        if provider.status() is not providers.Status.UNPROVISIONED:
            continue
        try:
            providers.resolve(provider.name)
        except providers.ProviderUnavailable:
            refused.append(provider.name)
        else:  # pragma: no cover - only reachable on a regression
            raise CheckFailed(
                f"unprovisioned external provider {provider.name!r} resolved without error"
            )
    return {"declared": [p.name for p in external], "correctly_refused": refused}


def check_research_kernel_imports() -> dict[str, Any]:
    from src.brahma import core, decomposition, feasibility, provenance, schemas

    modules = (core, decomposition, feasibility, provenance, schemas)
    return {"modules": [module.__name__ for module in modules]}


def check_water_benchmark_reproduces() -> dict[str, Any]:
    """Recompute the stored benchmark and compare against the recording.

    runtime.version is the only environment-dependent field, so it is compared
    separately: the recording pins the locked interpreter, this machine may be
    running another one, and that difference is reported rather than hidden.
    """
    from src.simulation.water_reference import evaluate, load_manifest

    recorded = json.loads(RECORDED_WATER.read_text(encoding="utf-8"))
    produced = evaluate(load_manifest())

    _require(
        {k: v for k, v in produced.items() if k != "runtime"}
        == {k: v for k, v in recorded.items() if k != "runtime"},
        "water benchmark diverged from its recorded output",
    )
    _require(
        {k: v for k, v in produced["runtime"].items() if k != "version"}
        == {k: v for k, v in recorded["runtime"].items() if k != "version"},
        "water benchmark runtime metadata diverged",
    )

    pinned = json.loads(ENVIRONMENT_LOCK.read_text(encoding="utf-8"))["python_version"]
    _require(
        recorded["runtime"]["version"] == pinned,
        "recorded benchmark provenance does not match the environment lock",
    )

    running = platform.python_version()
    serialized = json.dumps(produced, indent=2, sort_keys=True, allow_nan=False) + "\n"
    byte_identical = serialized.encode("utf-8") == RECORDED_WATER.read_bytes()
    if running == pinned:
        _require(byte_identical, "byte comparison failed on the pinned interpreter")

    return {
        "manifest_sha256": produced["manifest_sha256"],
        "pinned_interpreter": pinned,
        "running_interpreter": running,
        "byte_identical": byte_identical,
        "byte_comparison_enforced": running == pinned,
    }


def check_evidence_store_readable() -> dict[str, Any]:
    """The stored manifest and its recording must both be present and bound."""
    manifest = Path("benchmarks/water_reference.json")
    for path in (manifest, RECORDED_WATER, ENVIRONMENT_LOCK):
        _require(path.is_file(), f"missing evidence artifact: {path}")
    return {
        "artifacts": {
            str(path): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (manifest, RECORDED_WATER, ENVIRONMENT_LOCK)
        }
    }


CHECKS: tuple[tuple[str, Callable[[], dict[str, Any]]], ...] = (
    ("default_provider_is_local", check_default_provider_is_local),
    ("external_providers_refuse_cleanly", check_external_providers_do_not_silently_resolve),
    ("research_kernel_imports", check_research_kernel_imports),
    ("evidence_store_readable", check_evidence_store_readable),
    ("water_benchmark_reproduces", check_water_benchmark_reproduces),
)


def run() -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    started = time.monotonic()
    for name, check in CHECKS:
        begin = time.monotonic()
        try:
            detail = check()
        except Exception as exc:  # reported, never swallowed
            results.append(
                {
                    "check": name,
                    "passed": False,
                    "error": f"{type(exc).__name__}: {exc}",
                    "seconds": round(time.monotonic() - begin, 4),
                }
            )
        else:
            results.append(
                {
                    "check": name,
                    "passed": True,
                    "detail": detail,
                    "seconds": round(time.monotonic() - begin, 4),
                }
            )
    passed = sum(1 for row in results if row["passed"])
    return {
        "schema_version": 1,
        "passed": passed == len(results),
        "counts": {"passed": passed, "total": len(results)},
        "seconds": round(time.monotonic() - started, 4),
        "environment": providers.environment_report(),
        "checks": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit the receipt as JSON")
    parser.add_argument(
        "--receipt",
        type=Path,
        help="also write the JSON receipt here, from this same run",
    )
    args = parser.parse_args()

    # One execution. Writing the receipt from one run and rendering the human
    # view from another lets the two disagree, which would make the citable
    # artifact describe a run nobody saw.
    report = run()
    if args.receipt is not None:
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        env = report["environment"]
        print(f"Project Om local smoke test — {env['python_implementation']} {env['python_version']}")
        for row in report["checks"]:
            mark = "PASS" if row["passed"] else "FAIL"
            print(f"  [{mark}] {row['check']} ({row['seconds']}s)")
            detail = row.get("detail") or {}
            if detail.get("byte_comparison_enforced") is False:
                print(
                    f"         WARN byte comparison not enforced: lock pins "
                    f"{detail.get('pinned_interpreter')}, running "
                    f"{detail.get('running_interpreter')}"
                )
            if not row["passed"]:
                print(f"         {row['error']}")
        counts = report["counts"]
        print(f"{counts['passed']}/{counts['total']} checks passed in {report['seconds']}s")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
