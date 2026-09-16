# Reproduce verifier-v7

Use exact checkouts for operations commit `d025cbb3446ba040730a8aa26c537d7ecf0ba78b` and rejected PR #68 head `693e8b3f78d883ea1cbe92113e61886bc2b2c29d`.

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_verifier_v7.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_retained_v6_1.py
python -m unittest tests.test_phase1_combined tests.test_phase1_parallel_combined tests.test_improvement_integration
python -m unittest tests.test_evidence_root_v12 tests.test_evidence_root_v13 tests.test_evidence_root_v14 tests.test_evidence_root_v15
python -m unittest tests.test_workbench
python -m unittest tests.test_council_startup
python -m unittest discover -s tests
python -m compileall -q verifier_v7.py test_verifier_v7.py
```

Run every suite and direct verifier call twice. The positive direct result is `{'payloads': 15, 'operations_git_commands': 3, 'candidate_git_commands': 24}`.
