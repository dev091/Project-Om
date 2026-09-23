# Cycle 310 — P1-L01 independent reliability review of PR #251

- **Role:** `software_engineering::reliability_engineer`
- **Runtime ID:** `/root/cycle310_pr251_reliability_review`
- **UTC window:** `2026-09-23T07:05:00Z`–`2026-09-23T07:27:36Z`
- **Scope:** read-only independent review; no source, PR, operations, workflow, merge, authority, permission, credential, deployment, paid API, external-message, or physical-work mutation
- **Frozen PR head:** `0b87c228b37dc8c987d369b25ca369ca8a036a47`
- **Base main:** `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- **Authenticated Git tree:** `9dd961ed8dfee1f8ac32e04b86390433d83ccb85`
- **Final PR state read-back:** open, draft, unmerged, head unchanged

## Verdict

**REJECT / NOT_ACCEPTED.** The deterministic local provider, offline smoke, benchmark-drift rejection, secret non-emission, dirty rollback guard, and health non-certification controls work. However, 10 of 19 adversarial cases were consequential false accepts. The candidate is not reliable enough to publish as a trusted local runtime or citable execution-receipt mechanism.

This verdict does not reject the useful local-first direction. It rejects this exact head's acceptance claims and evidence boundary.

## Source reconstruction and provenance

GitHub's authenticated Git API returned commit `0b87c228…` with tree `9dd961ed…`. I recursively fetched every tree blob and reconstructed the checkout from those bytes:

- 80/80 repository blobs matched their authenticated Git blob SHA.
- Total authenticated blob bytes: 468,321.
- Local `git write-tree`: `9dd961ed8dfee1f8ac32e04b86390433d83ccb85` (exact match).
- All seven PR-changed blobs independently matched their GitHub blob identities.

The local commit object is intentionally not represented as the remote signed commit; only the exact authenticated tree was reconstructed. Tests were run on that exact tree.

## Baseline and positive execution evidence

1. Focused exact-tree baseline:
   - command: `python3 -m unittest tests.test_runtime_providers -v`
   - result: **15/15 PASS** in 0.041 s
   - embedded offline smoke: **5/5 PASS**
2. Hash-locked environment installation:
   - command: `.venv/bin/python -m pip install --require-hashes --only-binary=:all: -r requirements-cycle296.lock`
   - result: **22/22 locked packages installed** from cached wheels
3. Full exact-tree suite:
   - command: `.venv/bin/python -m unittest discover -s tests -p 'test_*.py' -v`
   - result: **59/59 PASS** in 0.531 s
4. Positive lifecycle:
   - real `make start` on loopback returned HTTP 200
   - `/health` retained `runtime_scope=planning_and_registry`, `model_backend_configured=false`, `independent_workers_started_by_api=0`, and `research_execution_verified_by_health=false`
   - `make restart` produced a new PID and HTTP 200
   - `make stop` released the port

These are software checks only. They do not certify model-backed agents, scientific execution, or institutional capability.

## Adversarial matrix

Executed 19 distinct cases: **10 false accepts, 0 false rejects**.

### Consequential false accepts

1. **Bogus external provisioning:** arbitrary nonempty `OM_JEV_API_KEY` plus an unreachable base URL marks Jev `available` and `resolve()` returns it; no adapter, reachability, identity, or version validation occurs.
2. **Fake local runtime:** any executable named `ollama` on `PATH`, even one exiting 127, marks `local-llm-runtime` available; no digest, version, health, or locality proof is checked.
3. **Mutable locality registry:** process-local mutation relabelled Jev `LOCAL`; adding a sentinel external entry let the complete 5/5 smoke pass. The receipt has no authenticated module/tree binding.
4. **Receipt tampering:** smoke receipt JSON has no source revision, tree SHA, self-hash, signature, or verifier; post-run result/count edits remain parseable and indistinguishable from the API contract.
5. **Interpreter drift is non-gating:** a simulated `3.13.99` runtime disables byte comparison and the benchmark check returns normally.
6. **No smoke time/output limits:** a substituted check emitted a >500 KB detail payload and passed; checks run inline without per-check timeout or output cap.
7. **Setup is not completely hash-locked:** `make setup` first runs unpinned `pip install --upgrade pip`, before the `--require-hashes` install.
8. **Foreign PID false ownership:** any unrelated process whose command line contains substring `src.council.api` is treated as owned and signalled by `make stop`.
9. **Start false success:** a fake interpreter that merely stayed alive for one second caused `make start` to report the council API even though no port was listening and no health response existed.
10. **Stop false success:** a matching child that ignored SIGTERM remained alive while `make stop` removed its pidfile and reported success.

### Correct rejections / controls

- Missing external-provider environment rejects with exact missing names.
- Unknown provider rejects; no fallback occurs.
- Credential values did not appear in provider reports.
- Water benchmark content drift rejected.
- Normal stale/foreign pidfile without the marker removed safely and killed nothing.
- Shell-like pidfile text was not executed.
- Dirty rollback without `FORCE=1` refused and preserved work.
- Health/status remained planning/registry only and did not claim workers or verified research.
- Normal deterministic offline smoke passed 5/5.

## CI inspection

- Workflow run: `35822604174`, job `107057475867`, conclusion success.
- It checked out synthetic merge `f7594f3b9ba39a36c23fedd484f9a4d2ae7f18fd`, not the frozen PR head.
- CI ran **59/59 PASS** in 0.355 s.
- The workflow uses mutable action tags `actions/checkout@v4` and `actions/setup-python@v5`, and installs unpinned `requirements.txt`, not the hash lock.
- Artifacts: **0**. Therefore CI supplies no exact-head immutable execution artifact.

## Required remediation before fresh review

1. Replace environment/binary presence with authenticated provider adapters: canonical config, executable/module digest and version, bounded health probe, and explicit external/local identity proof.
2. Bind every smoke receipt to exact repository commit/tree, module blobs, environment lock, command, bounded logs, and a verifiable receipt checksum/signature; ship a fail-closed verifier.
3. Make interpreter mismatch gating for acceptance and enforce deterministic per-check time/output limits.
4. Remove the unpinned pip bootstrap or bind it to a separately authenticated artifact/hash.
5. Replace cmdline substring PID ownership with a random process identity/nonce plus start-time/executable checks; wait boundedly for termination and escalate/fail closed.
6. Require start to verify the expected loopback port and exact health payload before reporting success.
7. Pin workflow actions by immutable SHA, install from the hash lock, and retain an exact-head artifact before acceptance.

## Evidence files and hashes

- `baseline-runtime-tests.log` — `45f34a5ab87e7122f95a0b9a96f251209e9fe3a476dac53e012bf30e06b72ebe`
- `full-locked-suite.log` — `d12f95361e0507a21fef0281ebd45f41e609bba648d38a77aede3aff4e7ff5c0`
- `attack-matrix.json` / `attack-matrix.log` — `1300a70cd9531c8b0f2cedb688d66cdc93bc7875ccd4d4727c5c8213191d3247`
- `attack_matrix.py` — `54d6617e817dd49db32f8aeee7d147f89a3b2e475f82e6c70cd89ef7c50090f1`

## Limitations

- No external provider was called and no paid model API was used; Jev live behavior remains unverified.
- Exact Git tree bytes were authenticated; the remote signed commit object was not recreated locally.
- CI's synthetic-merge run is reported separately and is not relabelled exact-head evidence.
- The attack harness is independent, local, analytical software testing; it is not scientific capability evidence.
