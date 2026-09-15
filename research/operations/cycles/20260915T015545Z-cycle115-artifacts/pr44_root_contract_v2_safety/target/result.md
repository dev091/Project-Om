# Cycle 114 PR #41 payload-root contract v2 candidate

## Verdict

`PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEW`

This append-only v2 candidate closes the three exact Cycle 113 rejection findings
without changing workbench, evaluator, worker, ledger, CAS, holdout or promotion
semantics. The historical five-payload construction remains byte-for-byte
reproducible: canonical preimage **1,277 bytes**, SHA-256
`bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`.

## Frozen source and binding

- Rejected PR #41 head/tree: `fa03b4d4492d91a3536e1efdfe7813b15781a8fb` /
  `1208987a435763fbaea11ee53e79d410a1872f8f`.
- Independent rejection evidence: `a974d88e79d3aea2825d193cdf7e188939cb1747`.
- Bound source evidence head: `fbb2e4119f2efa069f09b877cea67347dc172697`.
- Bound source manifest: Git blob `76c54a7b844e1e1d6fe3f8b7527cd5bf8621e988`,
  SHA-256 `2b3102ea6ff0e02ab09f0ae9881278c37bb042a774b33d7452d1befb16b3053b`,
  2,106 bytes.

The executable accepts only that byte-exact manifest copy. It binds the repository,
evidence head, original path, Git blob/body identity, root metadata and the exact
five-entry eligible payload set. There is no caller-supplied expected-root option.
Unknown or missing root fields, extra or missing payloads, manifest self-inclusion,
and caller-computed alternate roots fail closed.

## Rejection remediation

- `C113-REP-001`: strict JSON parsing rejects duplicate keys at every object depth
  and non-finite numeric constants before semantic validation.
- `C113-REP-002`: immutable manifest/body and exact eligible-set checks bind the CLI;
  alternate manifests and roots cannot become accepted authority.
- `C113-REP-003`: invalid Unicode, including lone surrogates, becomes a stable
  `PayloadRootError`, not a raw encoding exception.

## Execution evidence

- Supplied v1 suite: **6/6 ×2 PASS** (12 executions), drift 0.
- v2 suite: **20/20 ×2 PASS** (40 executions). It retains all **14 Cycle 113
  ambiguity scenarios per run** and adds six direct binding/downgrade controls.
- Contract-contradicting accepts / untyped exceptions / drift: **0 / 0 / 0**.
- Exact CLI replay and compile: PASS.
- Full unchanged repository gate: **147/147 PASS**; one benign existing
  `StarletteDeprecationWarning` is retained.

## Limits

This is bounded evidence-metadata hardening, not independent acceptance, production
authority, scientific or institutional capability certification, source-body
authentication, deployment, model-weight training, champion promotion or Phase 1
gate promotion. Fresh exact-head Safety and Reproducibility review remain required.
