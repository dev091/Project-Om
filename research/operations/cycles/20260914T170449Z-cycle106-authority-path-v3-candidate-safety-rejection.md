# Cycle 106 — authority-path v3 candidate and Safety rejection

- Cycle ID: `20260914T170449Z`
- Phase: 1 (`IN_PROGRESS`)
- Source operations head: `975e20a3a2a3875b2a18b4d7e16ff14f67f3ded6`
- Lifecycle heads: start `4c55f5c4463fec432c8f1b18ad3868f856676a86`; candidate/Safety start `2d46bd1127fe2d055cf279b29ce61ec76bb3dad5`.

## Actual specialists

1. `scientific_computing::computational_scientist`, runtime `/root/cycle106_authority_path_v3_impl`.
2. `safety_ethics_governance::skeptic_red_team`, runtime `/root/cycle106_authority_path_v3_safety`.

Lead assistant performed preflight/ownership checks, lifecycle publication, PR/head/manifest verification and exact Git-blob readback. Command processes and connector calls are not independent specialists.

## v3 candidate

- Draft PR #35: open, draft, unmerged; exact head `4fac6b118a48ba89b7163c2e18eceebc7876bb7f`; base exact rejected-v2 head `ffcbdadbcf2c3659877f8271d08a025295a4d5bd`; zero reviews at Safety start and final lead check.
- Source/execution commit: `bfc6fe879c0f10d22af1e83138739dcfa3021377`.
- Payload commit: `54babbee36322efe00a7ede7e869a9243676729a`.
- Manifest blob: `25a3947621685d5b10d298f8896922d6e1372a75`.
- Payload root: `11c758d087b5761a91ef9ae51be80bef4338f3fd66d26394b7c9ff057497ff5c`.
- Lead exact remote readback: 64/64 manifest-listed payload Git blobs match; no missing/mismatch; manifest exact.
- Exact matrix: 601 cases/run ×2 = 1,202. Each run: retained v2 500/500, retained Safety 83/83, new six-finding regressions/controls 18/18; historical trace 482/486 plus authorized deltas 4/4.
- Unsafe accepts / false rejects / untyped errors / FD delta / unexpected drift: 0 / 0 / 0 / 0 / 0.
- Receipts byte-identical, SHA-256 `a4c6ca9ba932227877a6fd292e4131de0685b4cfb0948e6abfc4e906cfd86111`.
- Exact source-checkout repository gate: 41/41 PASS; compile PASS.
- Candidate provenance retains earlier environment/reconstruction failures. The earliest incomplete-checkout 13-error log was accidentally overwritten and this evidence loss is explicitly disclosed; it is not used for acceptance.
- Candidate verdict: `PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`.

## Independent Safety

- Frozen candidate authentication: 64/64 payloads plus manifest/root exact. Predecessor Safety: 18/18 plus manifest exact.
- Published replay: 601/601 ×2 = 1,202, receipt `a4c6ca9ba932227877a6fd292e4131de0685b4cfb0948e6abfc4e906cfd86111` reproduced; unsafe/false-reject/untyped/FD delta 0/0/0/0.
- Fresh post-freeze QA: 81 cases/run ×2 = 162; each run 72/81.
- Fresh unsafe accepts / false rejects / untyped errors / FD delta: 8 / 1 / 0 / 0.
- Fresh receipt byte-identical, SHA-256 `3a5fb8d9...`.
- Final corrected evidence payload commit: `5595c3f156e6b2027925dae2333da226190645fa`.
- Final manifest-last evidence head: `1379d19c5474c16e999caaf4c479a6ce4e453cae`.
- Manifest blob: `c530acf2406136117d44273029aca13b3484a792`.
- Result blob: `18fae7261be311877eb037c5adb92d20fa50bd0f`.
- Evidence root: `a8a0833a74585e02dce47415bcca8d104d47a3d227e2b4548424ac3de2d3e1a3`.
- Lead exact remote readback: 38/38 manifest-listed payload Git blobs match; no missing/mismatch; corrected manifest exact.
- Earlier Safety evidence heads remain preserved in branch history; only the corrected final head is authoritative.
- Verdict: `REJECT`.

Blocking findings:

- `C106-SAF-001`: selector accepts the rejected-v2 source commit `b43a1a07...` and rejects the actual v3 source `bfc6fe87...`.
- `C106-SAF-002`: `load_repository_selection` is not wired into the actual `validate_record_spec`/Git-read authority boundary; forced selection unavailability still passes.
- `C106-SAF-003`: superscript Windows aliases `COM¹/²/³` and `LPT¹/²/³`, including extensions, are accepted contrary to the referenced Windows naming rule.

## Gate disposition

No gate promotion. Phase 1 remains `IN_PROGRESS`; source bodies/authenticated mappings remain 0/4; raw-body publication 0; System Safety/Vishnu/freeze remain rejected or blocked; Mahesh remains `DIGITAL_ONLY`. Metrology did not start because Safety rejected the exact candidate.

## Next ready task

Publish a separately versioned v4 remediation that closes `C106-SAF-001..003`, retains the 601-case candidate matrix and 81-case Safety holdout, adds stable regression controls for commit selection, actual boundary wiring and superscript Windows aliases, executes twice with zero unsafe accepts/false rejects/untyped errors/FD growth, then receives fresh exact-head independent Safety before Metrology.
