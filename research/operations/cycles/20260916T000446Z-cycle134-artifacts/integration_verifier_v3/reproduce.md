# Cycle134 verifier v3 reproduction

Exact rejected parent: PR #62 `a93eaa18356d644bb10d19fad995036b10b9db8b` / tree `b9d43d5f32882a9db64ca5cfeee6e3b70d277496`.

Fresh pre-fix command, run twice against PR #62:

`python pre_fix_pr62_adversarial.py -v`

Each run executed 13 independent probes and reproduced the Cycle133 rejection: five unsafe accepts, five untyped boundary errors, at least seven premature repository/path operations, one stderr-backpressure deadlock, drift zero.

Candidate commands, each run in two isolated supported Python environments:

- `python test_verify_source_map_v3.py -v` — 19/19 per environment.
- `python -m unittest -v tests.test_phase1_combined tests.test_phase1_parallel_combined tests.test_workbench tests.test_source_body_shared_key_mapping tests.test_count_provenance_v18` — 88/88 per environment.
- `python root_contract_v4/test_root_contract_v4.py -v` — 26/26 per environment.
- `python -m unittest -v tests.test_council_startup` — 3/3 per environment.
- `python -m unittest discover -s tests -p 'test_*.py' -v` — 358/358 per environment.
- `python -m compileall -q ...` — exit 0 per environment.
- `python verify_source_map_v3.py` — real Git-object replay PASS per environment, `entries=233 sources=3`.

One initial startup invocation used the host interpreter without FastAPI and failed before candidate execution. The retained log is `a-startup3-initial-failure.log`. One diagnosed retry used the already-present supported environment and passed 3/3; no repeated unchanged retry occurred.

Successful candidate test executions: `(19 + 88 + 26 + 3 + 358) * 2 = 988`. Compile and CLI runs are separately recorded and are not counted as unit-test executions.

This bounded software candidate does not authenticate missing external source bodies and does not certify scientific, institutional, production, or physical capability. Phase 1 remains `IN_PROGRESS`; authenticated external bodies remain `0/4`; promotions remain `0`; no merge occurred.
