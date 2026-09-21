"""Controller cache isolation derived from the exact manifest-bound workflow."""
from hashlib import sha256
from copy import deepcopy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml


EXACT_HEAD_EXPRESSION = "${{ github.event.pull_request.head.sha || github.sha }}"


def _python_cache_contracts(workflow_text: str) -> list[str]:
    """Return effective cache roots for every Python-bearing workflow step.

    GitHub Actions allows ``env`` at the job or step level.  Treating the
    workflow as YAML avoids coupling this gate to one indentation level or one
    cache declaration while preserving fail-closed path and revision checks.
    """
    workflow = yaml.safe_load(workflow_text)
    if not isinstance(workflow, dict) or not isinstance(workflow.get("jobs"), dict):
        raise ValueError("workflow jobs are missing")
    contracts: list[str] = []
    for job_name, job in workflow["jobs"].items():
        if not isinstance(job, dict) or not isinstance(job.get("steps"), list):
            raise ValueError(f"workflow job {job_name!r} has no steps")
        job_env = job.get("env", {})
        if not isinstance(job_env, dict):
            raise ValueError("job env must be a mapping")
        for index, step in enumerate(job["steps"]):
            if not isinstance(step, dict) or not isinstance(step.get("run"), str):
                continue
            commands = [line.strip() for line in step["run"].splitlines()]
            if not any(line.startswith("python ") for line in commands):
                continue
            step_env = step.get("env", {})
            if not isinstance(step_env, dict):
                raise ValueError("step env must be a mapping")
            cache = step_env.get("PYTHONPYCACHEPREFIX", job_env.get("PYTHONPYCACHEPREFIX"))
            if not isinstance(cache, str) or not cache:
                raise ValueError(f"Python step {job_name}[{index}] omits PYTHONPYCACHEPREFIX")
            if not (cache.startswith("/tmp/") or cache.startswith("${{ runner.temp }}/")):
                raise ValueError("Python cache must use an external absolute root")
            if any(token in cache for token in ("${{ github.workspace }}", "../", "/./")):
                raise ValueError("Python cache may not resolve into or traverse the repository")
            if EXACT_HEAD_EXPRESSION not in cache:
                raise ValueError("Python cache must bind the exact PR/push head")
            contracts.append(cache)
    if not contracts:
        raise ValueError("workflow has no Python-bearing steps")
    if len(contracts) != len(set(contracts)):
        raise ValueError("Python-bearing steps must use disjoint cache roots")
    return contracts


class ControllerCacheIsolationTests(unittest.TestCase):
    def test_controller_python_imports_use_external_cache_and_keep_checkout_clean(self):
        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / "research/operations/evaluation-authority.json").read_text())
        identity = manifest["execution_workflow"]
        self.assertEqual(set(identity), {"path", "git_blob_sha", "sha256", "size_bytes"})
        workflow = root / identity["path"]
        data = workflow.read_bytes()
        committed = subprocess.check_output(["git", "show", f"HEAD:{identity['path']}"], cwd=root)
        blob = subprocess.check_output(["git", "rev-parse", f"HEAD:{identity['path']}"], cwd=root, text=True).strip()
        self.assertEqual(data, committed)
        self.assertEqual(blob, identity["git_blob_sha"])
        self.assertEqual(sha256(data).hexdigest(), identity["sha256"])
        self.assertEqual(len(data), identity["size_bytes"])
        contracts = _python_cache_contracts(data.decode())
        self.assertGreaterEqual(len(contracts), 5)
        before = subprocess.check_output(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], cwd=root)
        self.assertEqual(before, b"")
        with tempfile.TemporaryDirectory(prefix="project-om-controller-pycache-") as temporary:
            cache = Path(temporary) / "pycache"
            env = dict(os.environ); env["PYTHONPYCACHEPREFIX"] = str(cache)
            completed = subprocess.run([sys.executable, "-c", "from src.council.workbench import _load_operations_source_authority"], cwd=root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertTrue(any(cache.rglob("*.pyc")))
        after = subprocess.check_output(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], cwd=root)
        self.assertEqual(after, before)
        self.assertFalse((root / "src/council/__pycache__").exists())

    def test_cache_contract_rejects_omission_local_relative_and_sha_substitution(self):
        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / "research/operations/evaluation-authority.json").read_text())
        workflow = yaml.safe_load((root / manifest["execution_workflow"]["path"]).read_text())
        job = next(iter(workflow["jobs"].values()))
        python_steps = [step for step in job["steps"] if isinstance(step, dict)
                        and isinstance(step.get("run"), str)
                        and any(line.strip().startswith("python ") for line in step["run"].splitlines())]
        self.assertGreaterEqual(len(python_steps), 5)
        attacks = (
            None,
            "${{ github.workspace }}/.cache/" + EXACT_HEAD_EXPRESSION,
            "relative/cache/" + EXACT_HEAD_EXPRESSION,
            "${{ runner.temp }}/cache-${{ github.sha }}",
            "${{ runner.temp }}/cache-HEAD",
        )
        for replacement in attacks:
            trial = deepcopy(workflow)
            trial_job = next(iter(trial["jobs"].values()))
            trial_steps = [step for step in trial_job["steps"] if isinstance(step, dict)
                           and isinstance(step.get("run"), str)
                           and any(line.strip().startswith("python ") for line in step["run"].splitlines())]
            if replacement is None:
                trial_steps[0].get("env", {}).pop("PYTHONPYCACHEPREFIX", None)
                trial_job.get("env", {}).pop("PYTHONPYCACHEPREFIX", None)
            else:
                trial_steps[0].setdefault("env", {})["PYTHONPYCACHEPREFIX"] = replacement
            with self.subTest(replacement=replacement), self.assertRaises(ValueError):
                _python_cache_contracts(yaml.safe_dump(trial, sort_keys=False))

    def test_cache_contract_accepts_disjoint_roots_and_rejects_reuse(self):
        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / "research/operations/evaluation-authority.json").read_text())
        workflow_path = root / manifest["execution_workflow"]["path"]
        workflow_text = workflow_path.read_text()
        contracts = _python_cache_contracts(workflow_text)
        self.assertEqual(len(contracts), len(set(contracts)))
        trial = yaml.safe_load(workflow_text)
        job = next(iter(trial["jobs"].values()))
        python_steps = [step for step in job["steps"] if isinstance(step, dict)
                        and isinstance(step.get("run"), str)
                        and any(line.strip().startswith("python ") for line in step["run"].splitlines())]
        python_steps[1].setdefault("env", {})["PYTHONPYCACHEPREFIX"] = contracts[0]
        with self.assertRaises(ValueError):
            _python_cache_contracts(yaml.safe_dump(trial, sort_keys=False))


if __name__ == "__main__":
    unittest.main()
