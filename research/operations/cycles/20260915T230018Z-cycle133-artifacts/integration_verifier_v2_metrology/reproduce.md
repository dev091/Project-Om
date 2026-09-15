# Cycle133 PR62 independent metrology reproduction

Review the immutable target PR #62 head `a93eaa18356d644bb10d19fad995036b10b9db8b`, tree `b9d43d5f32882a9db64ca5cfeee6e3b70d277496`. Authenticate that it is an open draft, is not merged, and is exactly two commits ahead of rejected PR #61 `1afbbb64b13bfd4c1859b31a9cb4c07478b2029b` with no divergence.

Use a full Git object store containing exact source commits PR3 `d2800e79b6cea92058e587e860553d44f3442fcf`, PR48 `60e92f7e88773319335c8875dd365c355a317f9b` and PR60 `b633ec2611728e2042bee2bb81c049a473c533a2`. From the exact checkout run:

```text
python research/operations/cycles/20260915T230018Z-cycle133-artifacts/integration_verifier_v2/verify_source_map_v2.py
python -m unittest -v research.operations.cycles.20260915T230018Z-cycle133-artifacts.integration_verifier_v2.test_verify_source_map_v2
python -m unittest -v tests.test_phase1_combined tests.test_phase1_parallel_combined tests.test_workbench tests.test_source_body_shared_key_mapping tests.test_count_provenance_v18
python research/operations/cycles/20260915T045542Z-cycle118-artifacts/root_contract_v4/test_root_contract_v4.py -v
python -m unittest -v tests.test_council_startup
python -m unittest discover -s tests -p 'test_*.py' -v
python research/operations/cycles/20260915T230018Z-cycle133-artifacts/integration_verifier_v2_metrology/fresh_metrology.py
```

Repeat under the two environments recorded in `commands.log`. The fresh probe independently recomputes the candidate artifact root, reads every selected blob from the declared source commit, compares it with the local exact bytes, checks complete PR3 and PR48 package enumeration, injects order/framing/type/path/count/commit/tree/blob contradictions, and proves that a content-only repository missing the source objects rejects with `GIT_COMMAND_FAILED`.

This reproduces a bounded software trust check. It does not authenticate the four missing external source bodies, certify scientific or institutional capability, authorize physical execution, merge the PR, or promote a candidate.
