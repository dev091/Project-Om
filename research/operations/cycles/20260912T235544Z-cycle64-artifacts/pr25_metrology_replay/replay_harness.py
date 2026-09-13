"""Independent PR25 metrology checks for controller authentication semantics.

This harness consumes the already archived controller-signed observation. It never
creates, reads, or persists a private signing key. The exact frozen checkout and
the archived implementation evidence are supplied explicitly on the command line.
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime
from hashlib import sha256
import json
import multiprocessing
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from cryptography.hazmat.primitives.serialization import load_pem_public_key


HEAD = "fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24"
TREE = "f7538e28c75c83c851d039a1624db0d54f72863c"
PARENT = "8f2c330c8562014c105982ab501bd9bac5f38e20"
EXPECTED_PATHS = (
    ("requirements.txt", "100644", "2ab21a2ce4e1b941b5afcc4172929eccde79ce09", 127),
    ("src/brahma/evidence_adapter.py", "100644", "1d0e656a3edfd954826f10c228364e3784bdd1b0", 28319),
    ("src/brahma/evidence_package_manifest.v2.json", "100644", "61c8b9472713d56e55c7eae95747dea8cbdb83a5", 1423),
    ("src/council/trusted_pr_observation.py", "100644", "774cc4b2a5a204f0d163206e39784aeaacfd6f86", 13416),
    ("tests/remote_binding_controller.py", "100644", "e2a69eedd32a47cf14c776f48936a87e9e541791", 369),
    ("tests/test_brahma_remote_binding_controller.py", "100644", "c420a99b8a8deb80e24d870280f1c4699fc99537", 10937),
    ("tests/test_brahma_safe_water_contract.py", "100644", "6dfca7984cd24891ec7476e58f7775b944769373", 35512),
)


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ("/usr/bin/git", "-C", str(root), *args),
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    ).stdout.strip()


def file_sha(path: Path) -> str:
    digest = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def race_worker(module_path: str, state_root: str, observation: bytes,
                attestation: bytes, local: dict[str, object], now_text: str,
                queue: multiprocessing.Queue) -> None:
    sys.path.insert(0, module_path)
    from src.council.trusted_pr_observation import TrustedPrObservationVerifier

    os.environ["PROJECT_OM_CONTROLLER_STATE_ROOT"] = state_root
    now = datetime.fromisoformat(now_text)
    try:
        TrustedPrObservationVerifier.production().verify(
            observation, attestation, local=local, now=now
        )
        queue.put({"accepted": True, "error": None})
    except (TypeError, ValueError) as exc:
        queue.put({"accepted": False, "error": str(exc)})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkout", required=True, type=Path)
    parser.add_argument("--implementation-artifacts", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--run-label", required=True)
    args = parser.parse_args()
    root = args.checkout.resolve()
    archive = args.implementation_artifacts.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(root))

    identity = {
        "head": git(root, "rev-parse", "HEAD"),
        "tree": git(root, "rev-parse", "HEAD^{tree}"),
        "parents": git(root, "show", "-s", "--format=%P", "HEAD").split(),
        "origin": git(root, "remote", "get-url", "origin"),
        "commit_count": int(git(root, "rev-list", "--count", f"{PARENT}..HEAD")),
    }
    identity["valid"] = identity == {
        "head": HEAD,
        "tree": TREE,
        "parents": [PARENT],
        "origin": "https://github.com/dev091/Project-Om.git",
        "commit_count": 1,
    }

    path_rows = []
    for path, expected_mode, expected_blob, expected_bytes in EXPECTED_PATHS:
        tree_line = git(root, "ls-tree", "HEAD", "--", path).split()
        mode, blob = tree_line[0], tree_line[2]
        actual_bytes = (root / path).stat().st_size
        current_blob = git(root, "hash-object", "--", path)
        path_rows.append({
            "path": path,
            "mode": mode,
            "blob": blob,
            "bytes": actual_bytes,
            "current_blob": current_blob,
            "valid": (mode, blob, actual_bytes, current_blob) ==
                     (expected_mode, expected_blob, expected_bytes, expected_blob),
        })

    manifest = json.loads((archive / "artifact-manifest.json").read_text())
    artifact_rows = []
    for item in manifest["artifacts"]:
        path = archive / item["path"]
        artifact_rows.append({
            "path": item["path"],
            "exists": path.is_file(),
            "bytes": path.stat().st_size if path.is_file() else None,
            "sha256": file_sha(path) if path.is_file() else None,
            "valid": path.is_file() and path.stat().st_size == item["bytes"] and
                     file_sha(path) == item["sha256"],
        })

    forbidden_name = re.compile(r"(?:private|secret).*\.(?:pem|key)$", re.I)
    pem_private = re.compile(br"BEGIN (?:OPENSSH |RSA |EC |ENCRYPTED )?PRIVATE KEY")
    private_key_hits = []
    for path in archive.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        relative = str(path.relative_to(archive))
        if forbidden_name.search(path.name):
            private_key_hits.append(relative + ":filename")
        try:
            if pem_private.search(path.read_bytes()):
                private_key_hits.append(relative + ":pem-body")
        except OSError:
            private_key_hits.append(relative + ":unreadable")

    requirements = (root / "requirements.txt").read_text().splitlines()
    cryptography_requirement = [line for line in requirements if line.startswith("cryptography")]
    from cryptography import __version__ as cryptography_version
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    from src.brahma.evidence_adapter import load_evidence_package, local_comparison_tuple
    from src.council.trusted_pr_observation import (
        PINNED_CONTROLLER_PUBLIC_KEY_B64, TrustedPrObservationVerifier,
    )
    import tests.test_brahma_safe_water_contract as btc

    btc.ROOT = root
    btc.BrahmaSafeWaterContractTests.setUpClass()
    try:
        receipt = load_evidence_package(
            root, authority_repository_root=btc.BrahmaSafeWaterContractTests.authority_root
        )
        local = local_comparison_tuple(receipt)
    finally:
        btc.BrahmaSafeWaterContractTests.tearDownClass()

    observation = (archive / "trusted-pr-observation.json").read_bytes()
    attestation = (archive / "connector-attestation.json").read_bytes()
    observation_value = json.loads(observation)
    observed = datetime.fromisoformat(observation_value["observed_at"][:-1] + "+00:00")
    pem_key = load_pem_public_key((archive / "controller-public.pem").read_bytes())
    pem_raw = pem_key.public_bytes(Encoding.Raw, PublicFormat.Raw)
    pinned_raw = base64.b64decode(PINNED_CONTROLLER_PUBLIC_KEY_B64, validate=True)

    control_state = output / "control-state"
    os.environ["PROJECT_OM_CONTROLLER_STATE_ROOT"] = str(control_state)
    first = TrustedPrObservationVerifier.production().verify(
        observation, attestation, local=local, now=observed
    )
    replay_error = None
    try:
        TrustedPrObservationVerifier.production().verify(
            observation, attestation, local=local, now=observed
        )
    except ValueError as exc:
        replay_error = str(exc)

    revoked_state = output / "revoked-state"
    digest = sha256(observation).hexdigest()
    revoked_path = revoked_state / "revoked" / digest
    revoked_path.parent.mkdir(parents=True)
    revoked_path.write_text("controller-revoked\n")
    os.environ["PROJECT_OM_CONTROLLER_STATE_ROOT"] = str(revoked_state)
    revocation_error = None
    try:
        TrustedPrObservationVerifier.production().verify(
            observation, attestation, local=local, now=observed
        )
    except ValueError as exc:
        revocation_error = str(exc)

    race_state = output / "race-state"
    context = multiprocessing.get_context("spawn")
    queue = context.Queue()
    workers = [context.Process(
        target=race_worker,
        args=(str(root), str(race_state), observation, attestation, local,
              observed.isoformat(), queue),
    ) for _ in range(8)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(30)
    race_rows = [queue.get(timeout=5) for _ in workers]
    race_accepted = sum(row["accepted"] for row in race_rows)
    race_rejected = len(race_rows) - race_accepted

    result = {
        "schema_version": "project-om.pr25-metrology-replay.v1",
        "run_label": args.run_label,
        "target": identity,
        "changed_paths": path_rows,
        "requirements": {
            "declared": cryptography_requirement,
            "installed_cryptography_version": cryptography_version,
        },
        "implementation_artifacts": {
            "manifest_count": manifest["artifact_count"],
            "verified_count": sum(item["valid"] for item in artifact_rows),
            "rows": artifact_rows,
        },
        "key_boundary": {
            "pinned_public_key_matches_archived_pem": pem_raw == pinned_raw,
            "public_key_bytes": len(pinned_raw),
            "private_key_hits": private_key_hits,
        },
        "exact_control": {
            "accepted": True,
            "authentication_state": first.authentication_state,
            "repository": first.repository,
            "repository_id": first.repository_id,
            "pull_request": first.pull_request,
            "head": first.head,
            "tree": first.tree,
            "base": first.base,
            "content_sha256": first.content_sha256,
            "tuple_sha256": first.tuple_sha256,
        },
        "durable_restart_replay": {
            "rejected": replay_error == "connector observation replay detected",
            "error": replay_error,
        },
        "revocation": {
            "rejected": revocation_error == "connector observation has been revoked",
            "error": revocation_error,
        },
        "atomic_race": {
            "workers": len(workers),
            "accepted": race_accepted,
            "rejected": race_rejected,
            "errors": sorted(row["error"] for row in race_rows if row["error"]),
        },
        "source_body_limit": {
            "count": 4,
            "state": "UNAVAILABLE_UNVERIFIED",
            "package_marker": receipt.source_body_limit,
        },
    }
    result["pass"] = all((
        identity["valid"],
        all(row["valid"] for row in path_rows),
        cryptography_requirement == ["cryptography>=46.0,<47.0"],
        manifest["artifact_count"] == len(artifact_rows) == 38,
        all(row["valid"] for row in artifact_rows),
        pem_raw == pinned_raw,
        not private_key_hits,
        first.head == HEAD and first.tree == TREE and first.base == PARENT,
        replay_error == "connector observation replay detected",
        revocation_error == "connector observation has been revoked",
        race_accepted == 1 and race_rejected == 7,
        receipt.source_body_limit == "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED",
    ))
    (output / "harness-result.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n"
    )
    print(json.dumps({
        "pass": result["pass"],
        "head": identity["head"],
        "changed_paths_verified": sum(row["valid"] for row in path_rows),
        "artifacts_verified": sum(row["valid"] for row in artifact_rows),
        "control_accepted": True,
        "replay_rejected": result["durable_restart_replay"]["rejected"],
        "revocation_rejected": result["revocation"]["rejected"],
        "race_accepted": race_accepted,
        "race_rejected": race_rejected,
        "private_key_hits": private_key_hits,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
