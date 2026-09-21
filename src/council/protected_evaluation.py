"""Reference-isolated, repository-bound numerical evaluation helpers.

This is a protocol boundary for inspected Project Om numerical fixtures, not an
untrusted-code sandbox and not a scientific-capability certificate.  Candidate
processes receive input vectors and return predictions; reference values remain in
the controller and are scored only after the process exits.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from importlib import metadata, util
from math import comb, fsum, isfinite
from pathlib import Path
from typing import Any, Mapping, Sequence
import json
import os
import platform
import subprocess
import sys

from .self_improvement import ImprovementPolicy, canonical, digest
from .improvement_ledger import EMPTY_LEDGER_HEAD, read_ledger


def _hex64(value: object, field: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
        raise ValueError(f"{field} must be a lowercase SHA-256 digest")
    return value


def case_identity(inputs: Sequence[float]) -> str:
    values = []
    for value in inputs:
        number = float(value)
        if not isfinite(number):
            raise ValueError("case inputs must be finite")
        values.append(number)
    return digest({"inputs": values})


def allocation_digest(records: Sequence[Mapping[str, Any]]) -> str:
    """Order-independent identity for the complete repository allocation."""
    normalized = []
    for record in records:
        if set(record) != {"case_id", "inputs", "split"}:
            raise ValueError("case allocation record has unknown or missing fields")
        case_id, split = record["case_id"], record["split"]
        if not isinstance(case_id, str) or not case_id or split not in {"development", "validation", "holdout"}:
            raise ValueError("invalid case allocation identity or split")
        inputs = [float(value) for value in record["inputs"]]
        normalized.append({"case_id": case_id, "inputs": inputs, "split": split,
                           "case_identity": case_identity(inputs)})
    return digest(sorted(normalized, key=lambda row: row["case_id"]))


def load_case_allocation(path: str | Path, *, expected_sha256: str,
                         ledger_rows: Sequence[Mapping[str, Any]] = ()) -> dict[str, Any]:
    """Load an exact repository allocation and reject case-level history reuse."""
    expected_sha256 = _hex64(expected_sha256, "expected_sha256")
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("case allocation bytes do not match repository-owned identity")
    value = json.loads(raw)
    if set(value) != {"schema_version", "allocation_id", "cases"} or value["schema_version"] != "1.0":
        raise ValueError("unsupported or incomplete case allocation")
    records = value["cases"]
    if not isinstance(records, list) or not records:
        raise ValueError("case allocation must be nonempty")
    ids = [row.get("case_id") for row in records]
    identities = [case_identity(row.get("inputs", ())) for row in records]
    if len(ids) != len(set(ids)) or len(identities) != len(set(identities)):
        raise ValueError("duplicate case ID or input identity across splits")
    value["allocation_digest"] = allocation_digest(records)
    consumed: set[str] = set()
    for row in ledger_rows:
        payload = row.get("payload", {})
        if payload.get("validation_consumed"):
            previous = payload.get("validation_case_identities")
            if not isinstance(previous, list) or any(not isinstance(item, str) for item in previous):
                raise ValueError("ledger validation history lacks case-level identities")
            consumed.update(previous)
    current = {identities[index] for index, row in enumerate(records) if row["split"] == "validation"}
    if consumed & current:
        raise ValueError("validation case identity already consumed; overlap/replay rejected")
    return value


def authenticate_external_ledger(
    path: str | Path, *, seed_path: str | Path, seed_identity: Any,
    expected_head: str,
) -> list[dict[str, Any]]:
    """Require an external ledger to start from exact authenticated seed bytes.

    The caller cannot bootstrap a fresh sequence-one chain: the seed is an exact
    repository-authority file and its separately supplied head must match the
    final record in that seed.  The returned rows are safe to pass to allocation
    history checks before the external single-writer ledger is appended.
    """
    if expected_head == EMPTY_LEDGER_HEAD:
        raise ValueError("empty ledger head cannot authenticate a durable ledger")
    _hex64(expected_head, "expected_head")
    seed = Path(seed_path).resolve(strict=True)
    ledger = Path(path).resolve(strict=True)
    seed_bytes = seed.read_bytes()
    if (sha256(seed_bytes).hexdigest() != seed_identity.sha256
            or len(seed_bytes) != seed_identity.size_bytes):
        raise ValueError("repository ledger seed differs from authenticated identity")
    if ledger.read_bytes() != seed_bytes:
        raise ValueError("external ledger does not match authenticated durable seed")
    rows = read_ledger(ledger, expected_head)
    if not rows or rows[-1]["entry_sha256"] != expected_head:
        raise ValueError("authenticated durable ledger head is absent")
    return rows


def candidate_payload(records: Sequence[Mapping[str, Any]]) -> bytes:
    """Serialize candidate-facing inputs. Reference answers cannot appear here."""
    payload = [{"case_id": row["case_id"], "inputs": list(row["inputs"])} for row in records]
    if any(set(row) != {"case_id", "inputs"} for row in payload):
        raise AssertionError("candidate payload contains protected fields")
    return (canonical(payload) + "\n").encode("utf-8")


def _file_identity(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"path": str(path.resolve()), "size_bytes": len(data), "sha256": sha256(data).hexdigest()}


def observed_runtime_identity(module_names: Sequence[str]) -> dict[str, Any]:
    """Bind the observed interpreter and resolved dependency/module artifacts."""
    executable = Path(sys.executable).resolve(strict=True)
    modules = []
    for name in sorted(set(module_names)):
        spec = util.find_spec(name)
        if spec is None or spec.origin is None:
            raise ValueError(f"dependency {name!r} is not resolvable")
        origin = spec.origin
        record: dict[str, Any] = {"name": name, "origin": origin}
        if origin in {"built-in", "frozen"}:
            record["runtime_identity"] = {
                "implementation": platform.python_implementation(),
                "version": platform.python_version(),
                "cache_tag": sys.implementation.cache_tag,
            }
        else:
            record["artifact"] = _file_identity(Path(origin).resolve(strict=True))
        try:
            record["distribution_version"] = metadata.version(name)
        except metadata.PackageNotFoundError:
            record["distribution_version"] = None
        modules.append(record)
    value = {
        "schema_version": "1.0",
        "interpreter": {**_file_identity(executable), "version": sys.version,
                        "implementation": platform.python_implementation(),
                        "cache_tag": sys.implementation.cache_tag},
        "modules": modules,
    }
    value["identity_sha256"] = digest(value)
    return value


@dataclass(frozen=True)
class FrozenCandidate:
    candidate_id: str
    version: str
    source_revision: str
    source_path: str
    source_sha256: str
    callable_qualname: str
    config: tuple[tuple[str, Any], ...]
    config_sha256: str
    runtime_identity_sha256: str
    identity_sha256: str


def freeze_candidate(authority: Any, candidate_id: str, config: Mapping[str, Any],
                     runtime_identity: Mapping[str, Any]) -> FrozenCandidate:
    """Reconstruct immutable execution identity immediately before launch."""
    if not getattr(authority, "verified", False) or candidate_id not in authority.candidate_specs:
        raise ValueError("candidate is not authorized by repository records")
    spec = authority.candidate_specs[candidate_id]
    frozen_config = tuple(sorted(dict(config).items()))
    config_sha = digest(dict(frozen_config))
    if config_sha != spec["config_sha256"]:
        raise ValueError("live candidate configuration differs from repository authority")
    runtime_sha = _hex64(runtime_identity.get("identity_sha256"), "runtime identity")
    source = authority.files[spec["source_path"]]
    identity = {
        "candidate_id": candidate_id, "version": spec["version"],
        "source_revision": authority.source_revision, "source_path": source.path,
        "source_sha256": source.sha256, "callable_qualname": spec["callable_qualname"],
        "config_sha256": config_sha, "runtime_identity_sha256": runtime_sha,
    }
    return FrozenCandidate(**identity, config=frozen_config, identity_sha256=digest(identity))


def run_prediction_subprocess(candidate: FrozenCandidate, payload: bytes, *, root: str | Path,
                              cache_dir: str | Path, timeout_seconds: float = 10,
                              maximum_output_bytes: int = 262144) -> dict[str, Any]:
    """Run the fixed repository predictor with inputs only; retain bounded output."""
    root, cache = Path(root).resolve(strict=True), Path(cache_dir).resolve()
    cache.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, str(root / "examples/protected_candidate.py"),
               "--candidate-id", candidate.candidate_id,
               "--steps", str(dict(candidate.config)["steps"])]
    env = {"PATH": os.environ.get("PATH", ""), "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
           "PYTHONHASHSEED": "0", "PYTHONPYCACHEPREFIX": str(cache)}
    try:
        completed = subprocess.run(command, cwd=root, env=env, input=payload,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   timeout=timeout_seconds, check=False)
        status, returncode = "succeeded", completed.returncode
        stdout, stderr = completed.stdout, completed.stderr
        if returncode != 0:
            status = "failed"
    except subprocess.TimeoutExpired as exc:
        status, returncode = "timed_out", None
        stdout, stderr = exc.stdout or b"", exc.stderr or b""
    if len(stdout) > maximum_output_bytes or len(stderr) > maximum_output_bytes:
        status = "output_limit_exceeded"
        stdout, stderr = stdout[:maximum_output_bytes], stderr[:maximum_output_bytes]
    result = {"status": status, "returncode": returncode,
              "stdout": stdout.decode("utf-8", "replace"),
              "stderr": stderr.decode("utf-8", "replace"),
              "input_sha256": sha256(payload).hexdigest(),
              "candidate_identity_sha256": candidate.identity_sha256,
              "command": command}
    result["result_sha256"] = digest(result)
    return result


def score_predictions(records: Sequence[Mapping[str, Any]], baseline: Sequence[float],
                      candidate: Sequence[float], policy: ImprovementPolicy) -> dict[str, Any]:
    if not (len(records) == len(baseline) == len(candidate)) or not records:
        raise ValueError("prediction/result cardinality mismatch")
    baseline_losses, candidate_losses, rows = [], [], []
    for record, base, proposed in zip(records, baseline, candidate):
        expected = float(record["expected"])
        base, proposed = float(base), float(proposed)
        if not all(isfinite(x) for x in (expected, base, proposed)):
            raise ValueError("non-finite reference or prediction")
        scale = max(1.0, abs(expected))
        b_loss, c_loss = abs(base / scale - expected / scale), abs(proposed / scale - expected / scale)
        baseline_losses.append(b_loss); candidate_losses.append(c_loss)
        rows.append({"case_id": record["case_id"], "case_identity": case_identity(record["inputs"]),
                     "baseline_prediction": base, "candidate_prediction": proposed,
                     "baseline_loss": b_loss, "candidate_loss": c_loss})
    b_mean = fsum(x / len(rows) for x in baseline_losses)
    c_mean = fsum(x / len(rows) for x in candidate_losses)
    reduction = (b_mean - c_mean) / b_mean if b_mean > 0 else None
    deltas = [b - c for b, c in zip(baseline_losses, candidate_losses)]
    wins, regressions = sum(x > 0 for x in deltas), sum(x < 0 for x in deltas)
    n = wins + regressions
    p_value = sum(comb(n, k) for k in range(wins, n + 1)) / 2 ** n if n else 1.0
    accepted = (reduction is not None and reduction >= policy.target_relative_error_reduction
                and regressions == 0 and p_value <= policy.significance_level)
    return {"metric": "mean_normalized_absolute_error_lower_is_better",
            "baseline_mean": b_mean, "candidate_mean": c_mean,
            "relative_error_reduction": reduction, "wins": wins,
            "validation_regressions": regressions, "sign_test_p_value": p_value,
            "candidate_for_review": accepted, "production_promotion_performed": False,
            "scientific_capability_certified": False, "cases": rows}


def build_checksum_index(root: str | Path) -> dict[str, Any]:
    root = Path(root).resolve(strict=True)
    entries = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.name != "checksum-index.json"):
        data = path.read_bytes()
        entries.append({"path": str(path.relative_to(root)), "bytes": len(data),
                        "sha256": sha256(data).hexdigest()})
    value = {"schema_version": "1.0", "entries": entries}
    value["index_sha256"] = digest(value)
    return value


def verify_checksum_index(root: str | Path, index: Mapping[str, Any]) -> bool:
    root = Path(root).resolve(strict=True)
    if set(index) != {"schema_version", "entries", "index_sha256"} or index["schema_version"] != "1.0":
        return False
    payload = {"schema_version": index["schema_version"], "entries": index["entries"]}
    if digest(payload) != index["index_sha256"]:
        return False
    expected = build_checksum_index(root)
    return expected["entries"] == index["entries"]
