# Reproduce verifier-v8

Use clean exact Git stores for operations commit `d025cbb3446ba040730a8aa26c537d7ecf0ba78b` and frozen PR69 head `3b29017f475cc5531263e025146d1ddb6a457c31`. The stores must have no replace refs, shallow file, grafts, alternates, common-dir redirection, worktree config, or traversal-changing local config.

Run twice, once with `PYTHONHASHSEED=0 TZ=UTC LC_ALL=C.UTF-8` and once with `PYTHONHASHSEED=8675309 TZ=Pacific/Kiritimati LC_ALL=C`:

```text
python -m unittest test_verifier_v8.py
python -m unittest test_verifier_v7.py
python -m unittest test_retained_v6_1.py
python -m unittest tests.test_phase1_combined tests.test_phase1_parallel_combined tests.test_improvement_integration
python -m unittest tests.test_evidence_root_v12 tests.test_evidence_root_v13 tests.test_evidence_root_v14 tests.test_evidence_root_v15
python -m unittest tests.test_workbench
python -m unittest tests.test_council_startup
python -m unittest discover -s tests
python -m compileall -q verifier_v8.py test_verifier_v8.py
```

The direct result is `{'payloads': 24, 'operations_git_commands': 3, 'candidate_git_commands': 32}`. The retained pre-remediation logs must remain `UNSAFE_ACCEPT` and do not confer acceptance on PR69.
