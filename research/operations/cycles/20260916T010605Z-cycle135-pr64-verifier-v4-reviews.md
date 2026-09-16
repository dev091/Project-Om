# Cycle 135 — verifier-v4 evidence publication and independent reviews

- Cycle: `20260916T010605Z`
- Final phase: `IN_PROGRESS`
- External bodies authenticated: `0/4`
- Promotions / merges / deployments / physical actions / paid APIs: `0`

## Preflight and ownership

The lead assistant re-read the current main plan/status/council/Research Council skill, operations README/state and Cycle134 result; live PR #1/#2/#3 instructions and review state; and frozen rejected PR #63. PR1/2/3/63 remained open drafts and unmerged, with no platform reviews on the inspected PRs. Revision 351 acquired exclusive writer ownership from revision 350 with zero running tasks. Cycle42 and all later rejected candidates remain rejected.

## Actual specialists

1. `scientific_computing::computational_scientist` — `/root/cycle135_verifier_v4` — completed.
2. `safety_ethics_governance::skeptic_red_team` — `/root/cycle135_pr64_safety` — completed independently.
3. `metrology_verification::reproducibility_reviewer` — `/root/cycle135_pr64_metrology` — completed independently.

Lead-assistant lifecycle/readback publication is not counted as specialist work.

## Frozen verifier-v4 candidate

- Draft PR: #64
- Branch: `integration/phase1-pr63-verifier-v4-cycle135`
- Head/tree: `15fbaf8551b5fadcff86d41186d788e69e26066a` / `65e8c40466cd7baa83c9329de8c10932d6836adc`
- Exact parent: rejected PR63 `67ceb3a4ff378f48a47e713f5692b12e3fdb3a68`
- Payload commit/tree: `25ab185a367f7fd09ff5b959071239bf71f16f45` / `1aedfb2477b349a9afeb9af6ac8eee5b354d1275`
- Manifest blob: `059f481177ac082c831e21582463736944364ce3`
- Declared package: 12 payloads, 3,178-byte real-LF preimage, root `ffd493997d89f8af983824a389ff54e641e31867b495ef610c7d6c145cd5f52c`

The writer reproduced all Cycle134 publication failures: invalid JSON suffix, 0/26 frozen-tree blob matches and literal-backslash-n framing. The successor publishes valid JSON and exact tree blob/byte/SHA bindings. Publication regressions passed 8/8 twice and compileall exited 0. The writer lacked an authenticated checkout, so it correctly left full exact-head functional replay pending and did not relabel inherited 988/988 evidence.

## Independent Safety — REJECT

Safety authenticated the exact publication and reproduced 12/12 blobs/sizes and the 3,178-byte root. Supplied tests passed 16/16 and the three retained attacks were typed-rejected twice.

Fresh 23-probe runs were deterministic and produced, per run, 21 unsafe accepts and 2 untyped errors. The verifier accepts non-exact framing, unsorted/duplicate/omitted payloads, caller-fabricated tree authority, unbound payload commit/tree/lineage and gate substitutions, extra/duplicate JSON fields, boolean integers, NaN and unsafe paths. Malformed tree forms escape as untyped errors. It performs zero repository reads, so local bytes plus caller mapping do not authenticate a repository tree.

- Verdict: `REJECT_FAIL_OPEN_MANIFEST_VERIFIER`
- Evidence head/tree: `08e50433ab5f01f95de7575e6eb8dfa47545f4a1` / `56a16fb0028a797bba8e5fbd1b848f0e3134d518`
- Evidence manifest/result: `fc2b8ad2000392f867cc122a9e3f6ba0b96dc342` / `c3f0fd2cc80352fae876df1f74b37f6382349f32`

## Independent Metrology — REJECT

Metrology independently established that the exact published bytes are correct: the manifest is one valid 5,068-byte JSON value plus one LF, 12/12 Git blobs/bytes/SHA-256 values match the payload tree, and the 3,178-byte LF root reproduces with drift 0.

It freshly ran publication 16/16, independent probes 26/26, functional suites 988/988, compileall exit 0 twice and direct real-Git verification twice for 233 entries / 3 sources. Four contradictions were still accepted in each environment: extra LF, duplicate path with recomputed root, omitted payload with recomputed count/root, and reversed noncanonical list.

- Verdict: `REJECT_VERIFIER_CONTRACT_EXACT_PUBLICATION_BYTES_PASS`
- Evidence head/tree: `9da517e2eacc1eb4e9aa553ee7c838cdb2d7be28` / `397fce2b19cf440541d92a899c1a92e2a63cb046`
- Evidence manifest/result: `967a07f54cb61f7955cf610a8a78167395ae3e7d` / `2ad5d5e3d642d7a030424eb5a3eaaf2985351ea4`

## Disposition and next task

PR64 remains open, draft, frozen and unmerged. Correct published bytes and green functional tests cannot override a fail-open verifier or missing repository authority.

- Ledger: 283 completed, 98 failed, 13 queued, 0 running
- State revision: 353
- State blob: `eb4ed00d7d39c6e8e7f6aef0ae1926163c1686c8`
- State commit: `cce011a7b9e7083eff79df510f79193437e2e462`

Next: publish a separately versioned verifier-v5 recovery from frozen PR64. Use a repository-backed loader pinned to the declared commit/tree; require exact one-LF framing, duplicate-key rejection, closed exact types/schema, sorted unique safe paths, exact equality to the repository-derived payload set, and bound repository/commit/tree/parent/root-algorithm/gate fields. Replay every Cycle135 finding twice, then obtain fresh exact-head Safety and Metrology reviews.
