"""One-shot replay of the fresh connector tuple against the exact PR #24 checkout."""

from datetime import datetime, timezone
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE / "work"
sys.path.insert(0, str(ROOT))

from src.brahma.evidence_adapter import load_evidence_package, local_comparison_tuple
from tests.remote_binding_controller import aggregate_authenticated_remote
import tests.test_brahma_safe_water_contract as btc

btc.ROOT = ROOT
btc.BrahmaSafeWaterContractTests.setUpClass()
try:
    receipt = load_evidence_package(
        ROOT,
        authority_repository_root=btc.BrahmaSafeWaterContractTests.authority_root,
    )
    local = local_comparison_tuple(receipt)
    remote = json.loads((HERE / "remote-observation.json").read_text())
    result = aggregate_authenticated_remote(
        local,
        remote,
        now=datetime(2026, 9, 12, 22, 45, 37, tzinfo=timezone.utc),
        seen_observation_digests=set(),
    )
    print(json.dumps({"local": local, "remote": remote, "result": result},
                     sort_keys=True, indent=2))
finally:
    btc.BrahmaSafeWaterContractTests.tearDownClass()
