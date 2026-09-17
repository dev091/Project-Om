# Cycle 159 — PR #2 workbench rejection and integration freshness audit

- Observation window: 2026-09-17T04:00:05Z–2026-09-17T04:10:59Z.
- Scope: independent read-only review and ancestry audit. No source, PR, main, permissions, deployment, credentials, billing, external messages or physical systems were modified.
- Main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; Phase 1 remains `IN_PROGRESS`.
- Preflight operations head was Cycle158 `e02b481f04c6ddd31a0ad192b90166bd0092c1af`. During this cycle another owner advanced operations to `9e84d82da5171d6108888876111f4d44d1bf6d85` for PR #90. That newer state was inspected and preserved before this append.

## Actual specialist lifecycle

At 2026-09-17T04:00:05Z both task-scoped specialists were observed running; the collaboration transport did not expose per-agent dispatch seconds. Both returned before 2026-09-17T04:08:38Z.

1. `/root/cycle159_p1w01_workbench_review` — `metrology_verification::reproducibility_reviewer`; task `P1-W01`; exact PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; completed; disposition `REJECT`.
2. `/root/cycle159_p1i01_freshness_audit` — `scientific_computing::synthesizer`; task `P1-I01`; exact PR #1/#2/#3/#89 ancestry audit; completed; disposition `PR3_CURRENT_FOR_PR1_PR2_BUT_SUPERSEDED_AS_INTEGRATION_SURFACE`.

CI jobs and Python processes below are execution evidence, not independent agents.

## P1-W01 exact target

- PR #2 commit/tree: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` / `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`.
- Authority manifest/policy blobs: `dc24300d99c75253bcaac4f3e11ad96799fe7a57` / `9b30b6e644c7dcfd5c9557c8f320dbf8feeafc77`.
- `repository_trust.py` `01e7c248c976065fbc5ea3e3f32b7ae66cd1b409`; `self_improvement.py` `7ffb6ebc451c5eac398257c42bfc86ef3506f1ec`; `improvement_ledger.py` `af19a7ed09bfec10fd0ec72c9b942ff477878456`; `workbench.py` `343aa0d3b6feb34e68815b92cace1d7241525f7f`.
- All 22 PR #2 changed-path blobs used locally matched the exact head.

## Execution evidence

- Exact-tree GitHub Actions run `34685642419`, job `103532045140`: synthetic merge `e6205901e21d819b1b92e25ecbc2e4ddfdfe7634` had the same tree as PR #2; `139/139` tests passed in 5.222 seconds.
- Local exact changed-blob suites: repository trust `6/6`, self-improvement `47/47`, workbench `40/40`, integration `5/5`; aggregate `98/98` passed.
- First direct-script CLI attempt failed `ModuleNotFoundError`; one diagnosed module-form retry succeeded. A symbolic `HEAD` diagnostic failed closed because the verifier requires an exact 40-character revision. Both negatives are retained.

## Reproduced blockers

1. **Transitive source closure:** a repository-backed manifest declared `entry.py` and policy but not imported `helper.py`. After authority mint, changing `helper.py` caused output `TAMPERED_UNLISTED_HELPER`; `all_succeeded=true` and `verify_batch_report=true` still resulted.
2. **Mutable callable configuration:** after `RepositoryAuthority.bind_candidate`, changing `functools.partial.keywords['steps']` from 8 to 800 kept `repository_authenticated=true` and declared config hash `c069d397df56c446955218a68f2477b09f2d80565034a9d3e4c45b266804f0a6`, but changed prediction `0.5188239393908405→0.5324596319537229`.
3. **Reference leakage:** an adversarial candidate walked stack frames, read `case.expected`, and manufactured 100% relative improvement, 30 wins and zero regressions. The report remained development-only/unauthenticated and did not promote, but protected evaluation did not isolate answers or policy.
4. **Ledger reset:** canonical `examples/run_workbench.py` creates each ledger inside a new output directory with the zero expected head. Two canonical executions accepted the same validation digest as sequence 1 with a zero predecessor, so cross-run learning history/reuse protection was absent.

## P1-W01 disposition

- Source identity/provenance: `REJECT`.
- Actual execution: exact-tree CI and bounded tests `PASS`; published dossier/prose identity `REJECT_STALE`. Example: dossier self-improvement blob `7809a4b8803f37ee6ca4e8716d5dad6a6a9debfe` versus final `7ffb6ebc451c5eac398257c42bfc86ef3506f1ec`.
- Development/validation reference protection: `REJECT`.
- Per-case regression veto: `PASS_BOUNDED`.
- Time/output/resource limits: `PASS_BOUNDED_TRUSTED_CODE`; real subprocess-group termination, monotonic direct/batch deadlines and 256 KiB retained-output cap work, but no CPU/memory/filesystem/network sandbox exists and low-level callbacks have only call-count limits.
- Ledger/promotion: no automatic production promotion or capability certification (`PASS_BOUNDED`); longitudinal canonical ledger integrity `REJECT`.
- Overall: `REJECT`.

Cycle49/Cycle50 PASS records remain historical evidence and are not relabelled; this fresh attack evidence changes current acceptance.

## Required separately versioned PR #2 recovery

Close transitive imports/startup hooks or execute from an isolated authenticated exact checkout; freeze/reverify callable configuration at execution; use a durable external ledger with an authenticated carried head; isolate reference answers/policy and retain the frame attack as a regression; regenerate exact-head dossiers/receipts; then obtain fresh independent Safety and Metrology reviews.

## P1-I01 ancestry result

- PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0` / tree `43e679a004c91db861c7072438c6e3d86ceee677`.
- PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` / tree `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`.
- PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf` / tree `38bf9c5d6219f703ba285abff26fedb2ff6de0fe`.
- PR #89 `b260c839bbe0c62ef8848c330a44b57a6d221557` / tree `bcb128c197ee825a3410981167b98f11fdbbc34c`.

PR #3 has current PR #1/#2 heads as exact ordered parents. PR #89 is 48 commits ahead, zero behind, with merge base exactly PR #3. Recursive-tree checks preserved PR #1 `19/19`, PR #2 `22/22`, PR #3 `47/47`, and PR #3-only `6/6` changed blobs. PR3→PR89 is 432 additions, zero deletions and one modified pre-existing path, `src/brahma/decomposition.py`, outside the PR #1/#2/#3 changed sets.

Thus future integration must inherit exact PR #89 rather than rewrite old PR #3/main history.

## Concurrent PR #90 observation and ownership boundary

While this review was running, another owner opened PR #90 from exact PR #89. Operations checkpoint `9e84d82da5171d6108888876111f4d44d1bf6d85` authenticates earlier PR #90 preview head `b423956b8237ca232d3bd3a59681ae397644edea`. Before this record was written, PR #90 moved to `7d10261c3afbd8c22076356703e4be79df2dd0fa`, tree `22e0e2a6a5ec95cf213d5a48487525ed59373915`; exact-head runs were one success (`35180756613`) and two failures (`35180756404`, `35180756382`). This cycle did not modify or retry that concurrently owned branch.

PR #90 inherits the rejected PR #2 workbench path through PR #89. Its analytical-preview work may remain separately reviewable, but it cannot clear P1-W01, integration acceptance, Vishnu, Mahesh or Phase 1 gates. The older `b423956…` checkpoint is not exact-head evidence for current `7d10261…`.

## Current gates and next ready task

- P1-W01: `REJECTED`.
- PR #89 source-mapping scope retains its Cycle158 bounded Safety/Metrology passes; this review does not relabel them.
- PR #90 is moving/concurrently owned and has failing current-head workflows; no intervention was made.
- All inspected PRs remain draft/open/unmerged; main is untouched.
- External source bodies remain `0/4`; Vishnu remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.
- No scientific capability, production, deployment, physical execution or matter-creation claim is authorized.

Next ready task after PR #90 ownership stabilizes: `ai_for_science::computational_scientist` implements a separately versioned PR #2 recovery for the four attacks. Independent Safety and Metrology then review that exact published head. Any combined integration refresh must start from the stable PR #89/PR #90 lineage and must not claim acceptance while P1-W01 is rejected.

## Limits

The local host was a later integration checkout, not a pristine full PR #2 checkout; all changed source/test paths used matched exact PR #2 blobs, while exact-tree CI supplies full-tree execution. The PR #2 commit is unsigned; its signed synthetic merge has the identical tree. Hash chains diagnose integrity but are not signatures or external authentication.
