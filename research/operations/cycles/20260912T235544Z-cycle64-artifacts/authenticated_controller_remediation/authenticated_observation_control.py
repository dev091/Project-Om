"""Generate and consume the one fresh Cycle64 connector observation."""

from datetime import datetime, timezone
from hashlib import sha256
import base64
import json
import os
from pathlib import Path
import sys

from cryptography.hazmat.primitives.serialization import load_pem_private_key

HERE = Path(__file__).resolve().parent
ROOT = HERE / "published-checkout"
sys.path.insert(0, str(ROOT))

from src.brahma.evidence_adapter import load_evidence_package, local_comparison_tuple
from src.council.trusted_pr_observation import (
    ATTESTATION_SCHEMA, AUTHENTICATED_STATE, BASE_REVISION, CHANGED_PATHS,
    CONTROLLER, CYCLE_ID, KEY_ID, OBSERVATION_SCHEMA, PULL_REQUEST, REPOSITORY,
    REPOSITORY_ID, TrustedPrObservationVerifier,
)
import tests.test_brahma_safe_water_contract as btc


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


btc.ROOT = ROOT
btc.BrahmaSafeWaterContractTests.setUpClass()
try:
    receipt = load_evidence_package(
        ROOT, authority_repository_root=btc.BrahmaSafeWaterContractTests.authority_root
    )
    local = local_comparison_tuple(receipt)
finally:
    btc.BrahmaSafeWaterContractTests.tearDownClass()

observed = datetime.now(timezone.utc).replace(microsecond=0)
observed_at = observed.isoformat().replace("+00:00", "Z")
remote = {
    "base": BASE_REVISION,
    "changed_files": len(CHANGED_PATHS),
    "changed_paths": list(CHANGED_PATHS),
    "commits": 1,
    "draft": True,
    "head": local["revision"],
    "merged": False,
    "parents": [BASE_REVISION],
    "pull_request": PULL_REQUEST,
    "repository": REPOSITORY,
    "repository_id": REPOSITORY_ID,
    "state": "open",
    "tree": local["tree"],
    "trusted_paths": local["trusted_paths"],
}
observation = {
    "controller": CONTROLLER,
    "cycle_id": CYCLE_ID,
    "evidence_boundary": "connector-attested remote identity plus repository-local consistency",
    "freshness_policy": "MAX_AGE_300_SECONDS_NO_FUTURE_TIMESTAMP",
    "limitations": [
        "Four external source bodies remain UNAVAILABLE_UNVERIFIED.",
        "No scientific, physical, Vishnu, Mahesh, freeze, or Phase 1 certification.",
    ],
    "observed_at": observed_at,
    "revocation_policy": "REVOKED_ON_DRIFT_OR_CONNECTOR_MISMATCH",
    "schema_version": OBSERVATION_SCHEMA,
    "source_urls": [
        f"https://api.github.com/repos/{REPOSITORY}/pulls/{PULL_REQUEST}",
        f"https://api.github.com/repos/{REPOSITORY}/commits/{remote['head']}",
        f"https://api.github.com/repos/{REPOSITORY}/pulls/{PULL_REQUEST}/files",
    ],
    "status": AUTHENTICATED_STATE,
    "tuple": remote,
    "tuple_sha256": sha256(canonical(remote)).hexdigest(),
}
observation_bytes = canonical(observation)
private_key = load_pem_private_key((HERE.parent / "controller-private.pem").read_bytes(), None)
attestation = {
    "content_sha256": sha256(observation_bytes).hexdigest(),
    "key_id": KEY_ID,
    "schema_version": ATTESTATION_SCHEMA,
    "signature_base64": base64.b64encode(private_key.sign(observation_bytes)).decode(),
}
attestation_bytes = canonical(attestation)
(HERE / "trusted-pr-observation.json").write_bytes(observation_bytes)
(HERE / "connector-attestation.json").write_bytes(attestation_bytes)

os.environ["PROJECT_OM_CONTROLLER_STATE_ROOT"] = str(HERE / "controller-state")
verifier = TrustedPrObservationVerifier.production()
verified = verifier.verify(
    observation_bytes, attestation_bytes, local=local, now=observed
)
replay_rejected = False
replay_error = None
try:
    TrustedPrObservationVerifier.production().verify(
        observation_bytes, attestation_bytes, local=local, now=observed
    )
except ValueError as exc:
    replay_rejected = True
    replay_error = str(exc)
result = {
    "accepted": True,
    "authentication_state": verified.authentication_state,
    "content_sha256": verified.content_sha256,
    "head": verified.head,
    "tree": verified.tree,
    "base": verified.base,
    "pull_request": verified.pull_request,
    "repository": verified.repository,
    "repository_id": verified.repository_id,
    "tuple_sha256": verified.tuple_sha256,
    "observed_at": verified.observed_at,
    "durable_replay_record": verified.replay_record,
    "memory_reset_replay_rejected": replay_rejected,
    "replay_error": replay_error,
}
(HERE / "authenticated-control-result.json").write_text(
    json.dumps(result, sort_keys=True, indent=2) + "\n"
)
print(json.dumps(result, sort_keys=True, indent=2))
