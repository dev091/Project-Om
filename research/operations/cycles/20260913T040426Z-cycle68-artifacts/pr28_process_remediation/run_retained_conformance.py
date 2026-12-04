#!/usr/bin/env python3
"""Run the retained Cycle 68 matrix against a supplied exact local candidate."""

from __future__ import annotations

import importlib.util
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys


if len(sys.argv) != 5:
    raise SystemExit("usage: run_retained_conformance.py REPO REMOTE_HEAD SCRIPT OUTPUT")

repo = Path(sys.argv[1]).resolve()
remote_head = sys.argv[2]
source = Path(sys.argv[3]).resolve()
output = Path(sys.argv[4]).resolve()
spec = importlib.util.spec_from_file_location("cycle68_retained_conformance", source)
if spec is None or spec.loader is None:
    raise SystemExit("retained conformance module could not be loaded")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def git(*args: str) -> str:
    return subprocess.run(
        ("/usr/bin/git", "-C", str(repo), *args), check=True,
        capture_output=True, text=True,
    ).stdout.strip()


module.EXPECTED_LOCAL_COMMIT = git("rev-parse", "HEAD")
module.EXPECTED_REMOTE_HEAD = remote_head
module.EXPECTED_TREE = git("rev-parse", "HEAD^{tree}")
module.EXPECTED_PARENT = "88f0617d4c6bed4fe08c279a6e823f4cc19a480c"
module.EXPECTED_ORIGIN = "https://github.com/dev091/Project-Om.git"
module.EXPECTED_PATHS = 6


def materialize(tpo, repository: Path, root: Path):
    """Materialize the retained matrix using the Cycle 68 provenance anchor."""
    controller = root / "controller"
    state = root / "audit-state"
    controller.mkdir(mode=0o700)
    state.mkdir(mode=0o700)
    anchor = (
        repository
        / "tests/fixtures/controller/cycle68-pr28-safety-provenance.json"
    ).read_bytes()
    module.write_private(controller / "source-provenance.json", anchor)
    payload = tpo._expected(fresh=True)
    payload["accessed_at"] = datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")
    observation = module.canonical(payload)
    module.write_private(controller / "native-pr-observation.json", observation)
    journal, seal = module.initial_state(tpo)
    module.write_private(state / "journal.json", journal)
    module.write_private(state / "seal.json", seal)
    module.write_private(state / "journal.lock", b"")
    (state / "revoked").mkdir(mode=0o700)
    return controller, state, observation


module.materialize = materialize
sys.argv = [str(source), str(repo), str(output)]
module.main()
