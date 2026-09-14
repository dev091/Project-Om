# Project Om Cycle 103 — authority join v7 acceptance-policy contradiction

## Outcome

Cycle 103 completed one bounded recovery attempt and preserved a deterministic negative result. The v7 implementation closes the eight Cycle 101 attack surfaces in its new and directly retained checks, but the required aggregate cannot pass because two immutable historical review matrices encode four positive-control expectations that contradict the Cycle 102 portable-path policy. No v7 candidate, feature branch or draft PR was published. Phase 1 remains `IN_PROGRESS`; no gate was promoted.

## Actual specialist execution

- role: `scientific_computing::computational_scientist`
- runtime: `/root/cycle103_authority_join_v7`
- task: `phase1-brahma-water-source-body-authority-join-7-remediation-2`
- status/verdict: `failed` / `FAIL_PRESERVED_POLICY_CONTRADICTION_NO_CANDIDATE`

The lead assistant performed preflight/ownership and PR-head checks, lifecycle recording, local receipt/hash inspection, and exact remote readback. No independent Safety or Metrology specialist started because no immutable candidate exists.

## Preflight and ownership

- source operations head: `608b829720a7a1a611c83f909871f959a2016ee4`
- starting state blob/revision: `709aac6ccd86384c50061dbaed7885d636e29a12` / 254
- running operations before start: 0
- lifecycle commits: start note `6fdc9d7a79a2e07d48b4123b445535d927eb3cd9`; running state `6d74a4cbcd348b91e050b04472e50353368b8a73`
- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1/#2/#3: `934fc0194b014b65588191f61ec698ffe1d864d0` / `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` / `d2800e79b6cea92058e587e860553d44f3442fcf`; all open draft, unmerged, 0 reviews
- source PR #33: `a05ac6dc769885ff91b111b51978efa2e7f43377`; open draft, unmerged, 0 reviews
- no concurrent owner wrote the v7 feature scope

## Executed acceptance evidence

The exact aggregate ran twice under the declared 30-second, 262144-byte stdout and 65536-byte stderr limits.

- cases: **486 per run ×2 = 972 executions**
- result per run: **482/486**
- components per run: v6 core **220/220**; prior-92 **92/92**; retained fresh-67 **65/67**; retained fresh-31 **29/31**; Cycle 101 fresh-52 **52/52**; new v7 regressions **24/24**
- unsafe accepts / false rejects / untyped errors / FD delta: **0 / 4 / 0 / 0**
- stdout/stderr per run: 145479 / 0 bytes
- both bounded wrappers: within limits, no timeout
- receipts: byte-identical SHA-256 `bb653ab857f2cb4b898b9a4867dc54c4c1f2c91e07c23c22a6be8dccc3c5e0bb`
- process exit: 1, correctly rejecting candidate acceptance

Lead local inspection reproduced the manifest SHA, identical receipt hashes and byte equality. Exact Git readback at the immutable evidence head confirmed manifest blob `86e57ddb5a33974f1e39c434cc6d3666af4904ec`, result blob `a6b9f7610b95168a83d06cbbe2b6f14da6b7f321`, and the same blob `8074ad1d476e027c96e4b268b068905a40916eb8` for both aggregate receipts.

## Preserved contradictions

- `C103-MATRIX-POLICY-001`: `cycle99_fresh_v4_retained::FRESH-CTRL-006-NONDRIVE-COLON` expects `dir:part/...` to pass, while v7 rejects colon/ADS aliases.
- `C103-MATRIX-POLICY-002`: `cycle99_fresh_v4_retained::FRESH-CTRL-007-DIGIT-COLON` expects `1:/...` to pass, while v7 rejects the same class.
- `C103-MATRIX-POLICY-003`: `cycle100_fresh_v5_retained::FRESH-PATH-CTRL-003-C1-NEL` expects a C1 NEL path to pass, while v7 rejects C1 controls.
- `C103-MATRIX-POLICY-004`: `cycle100_fresh_v5_retained::FRESH-PATH-CTRL-004-BIDI-RLO` expects a bidi RLO path to pass, while v7 rejects bidi controls.

Historical harness blobs remain immutable: fresh-67 `daf968ff8d725c94827ee531412b91887c48fb6b`; fresh-31 `0aa5601ac7642006c45158361e37cf0c063d237e`. They were not edited or relabelled.

## Immutable failed-evidence publication

- payload commit: `cbcb7bfb487c10e237daa836d15010a45710627c`
- manifest-last head: `6bcfbe4ca36724d98a14e8c6ec750435d2339b94`
- payloads: **25/25** exact Git blob, size and content readback
- manifest: **1/1** exact
- manifest blob / bytes / SHA-256: `86e57ddb5a33974f1e39c434cc6d3666af4904ec` / 5994 / `1a1308072a8c70c602022acdb5ac3a9a160db994361349ea23894098ebd8616f`
- payload root: `14406f8bf291914be432d8388b0c2397d5a644ccbcc120b5e8dc637c38ef491c`

## Gate disposition and next task

- source bodies/mappings: 0/4
- raw publication/promotions: 0/0
- RPV-009: operationally blocking
- System Safety / Vishnu / freeze: rejected
- Mahesh: `DIGITAL_ONLY`
- Metrology: blocked
- Phase 1: `IN_PROGRESS`

Next ready work is a separately versioned matrix-policy migration that preserves all historical matrices verbatim, records explicit supersession and replacement expectations for the four conflicting controls, and receives independent Safety review before v7 is rebuilt. Historical failures must never be rewritten merely to make the aggregate green.
