from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(sys.argv[1]).resolve()
OUT = Path(sys.argv[2]).resolve()
sys.path.insert(0, str(ROOT))
from tests.test_brahma_contract_v9 import BrahmaContractV9Tests

BrahmaContractV9Tests.setUpClass()
try:
    target = BrahmaContractV9Tests.target
    authority = BrahmaContractV9Tests.authority
    scripts = ROOT / "research/operations/cycles/20260916T074246Z-cycle142-artifacts/brahma_contract_v9"
    for run in ("a", "b"):
        for name, script in (
            ("implementation", scripts / "replay_implementation15_v9.py"),
            ("independent", scripts / "replay_independent_v9.py"),
        ):
            destination = OUT / f"{name}-{run}"
            destination.mkdir(parents=True, exist_ok=False)
            environment = os.environ.copy()
            environment.update({
                "PROJECT_ROOT": str(ROOT),
                "MATRIX_TARGET": str(target),
                "MATRIX_AUTHORITY": str(authority),
                "MATRIX_OUT": str(destination),
            })
            result = subprocess.run(
                [sys.executable, str(script)], cwd=ROOT, env=environment,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                timeout=180, check=False,
            )
            (destination / "execution.log").write_text(result.stdout)
            (destination / "exit-status.txt").write_text(str(result.returncode) + "\n")
            print(name, run, result.returncode)
finally:
    BrahmaContractV9Tests.tearDownClass()
