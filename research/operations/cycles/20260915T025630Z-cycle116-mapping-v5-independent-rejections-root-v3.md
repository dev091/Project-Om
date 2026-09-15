# Cycle 116 — independent mapping-v5 rejections and root-contract v3 candidate

- Cycle ID: `20260915T025630Z`
- Phase: Phase 1 remains `IN_PROGRESS`
- Actual specialists: independent Safety and Metrology reviewers on immutable PR45, plus a Computational Scientist on non-overlapping root-contract v3.
- Promotions: 0. Institutional mapping/authentication/acquisitions/bodies remain `0/4`; raw publication remains 0.

## Preflight

Current `main` remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; current operations was `6a75e094ecbae228739cd0924441db1b5a452bde`, state revision 294, 227 completed/88 failed/13 queued and no running work. Required plan/status/council/skills/operations documents and Cycle115 were read from current refs. PR1/2/3 remained draft at `934fc019`/`5bdfbc6`/`d2800e7` with zero reviews. PR45 was frozen at `5be0fe5`; PR44 at `a3c336e`. Branch-specific AGENTS, workbench skill and integration plan were read from PR29, PR2 and PR3. No stale run or ownership collision existed.

## Safety — exact PR45

Runtime `/root/cycle116_mapping_v5_safety` authenticated 29/29 payload identities and replayed `1,908/1,908` supplied executions. Fresh 117 x2 receipts were identical, but per run had 3 unsafe accepts, 9 untyped errors and 6 wrong-type SHA-256 calls, FD delta 0.

Verdict: `REJECT_MANIFEST_ROOT_ALGORITHM_MISMATCH_AND_INTERNAL_RAW_BOUNDARY_FAILURES`.

The manifest declares lexicographically sorted complete lines, but the exact 6,065-byte sorted preimage hashes to `d876999899c5ec82207439c315e3ebec885f4b4a234a93bf0131b36012b3d83c`, not `76c277ae...`; the declared root is manifest-array order. Additional findings cover `_verify_identity` hashing non-bytes before rejection, exact typing of `max_bytes`, and explicit depth limits. Evidence head: `f5b88e3e44c6ae0062672ec04de27c82e7db512a`.

## Metrology — exact PR45

Runtime `/root/cycle116_mapping_v5_metrology` independently authenticated 29/29 payload rows, 34/34 execution source/test paths and 3/3 authority records. It replayed `1,908/1,908` plus repository 60/60 x2 with zero behavioral drift, untyped error, misclassification or FD delta across shuffled order, hash seeds, locales and time zones.

Verdict: `REJECT_PAYLOAD_ROOT_MISMATCH_AND_HOST_PATH_CONTAMINATION`.

It independently reproduced the same sorted root `d8769998...` twice rather than the declared `76c277ae...`. Two root-covered gate logs also embed undeclared absolute interpreter paths. Evidence head: `316965be8e0470673b6b1d5d407be9507e1d6fce`.

## Root-contract v3 candidate

Runtime `/root/cycle116_root_contract_v3` published draft PR46 at exact head `27abfeff7af256c45e72dec8f6d1e432662186ff`. It implements bounded strict JSON, exact built-in string/path types, portable path controls and pinned Git-object acquisition while preserving the historical 1,277-byte `bf474cfb...` root.

Tests: v1 6/6 x2, v2 20/20 x2, v3 23/23 x2, published Safety 80/80 x2, Repro 24/24 x2 and repository 147/147—453 aggregate passes, with unsafe accepts/false rejects/untyped errors/FD/drift `0/0/0/0/0`. An incomplete-checkout false start with 17 missing environment/file errors was diagnosed and preserved, not counted as candidate evidence. All 11/11 published blobs passed exact readback. Candidate package root: `498a7470...`; fresh independent Safety and Reproducibility are required.

## Gate state and next

Cycle42 and all subsequent rejections remain preserved. Green supplied suites do not certify scientific or institutional capability. Vishnu/freeze remain unresolved; Mahesh remains `DIGITAL_ONLY`.

Next critical recovery is mapping v6: enforce the documented sorted root using `d8769998...`, canonicalize or exclude declared host-only interpreter fields from root-covered logs, exact-type every internal raw input and `max_bytes`, and implement explicit depth bounds. After a frozen head exists, independent Safety and Metrology must replay it. PR46 independently awaits Safety and Reproducibility review.
