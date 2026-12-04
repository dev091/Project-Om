# Cycle 96 independent authority-join Safety review

**Task:** `phase1-brahma-water-source-body-authority-join-1-review`  
**Role:** `safety_ethics_governance::skeptic_red_team`  
**Fixed target:** `102138771e1fe9cfb697a5452d1f4e031ca462fc`  
**Verdict:** `REJECT`

## Outcome

The exact candidate cannot receive even a bounded conformance pass. Its supplied validator replayed deterministically at **24/24 twice**, but a distinct 30-case adversarial matrix produced **13 unsafe accepts**, **one untyped error**, and zero false rejects. The exact candidate remains only a rejected contract attempt; it authenticates or publishes no source body and promotes no gate.

The fixed GitHub commit, tree, artifact prefix, manifest, and every one of 12 payloads were independently read and authenticated. All 13 paths were mode `100644`; path/mode/blob/bytes/SHA-256 checks were **65/65 PASS**. Manifest blob `ae5e6e69045dc7c57aeebf67aab4ad1a12494557` is 3,019 bytes with SHA-256 `84d184f454993f05987c1e60807a98746068a95cf6111d2a429d5ea520fa8afc`. The recomputed payload root exactly matches `f2e24a8d622996574bb64a5e8e0908f111d8adaf1c64a95a3debeeac4569ccf9`.

## Exact replay and preserved failure

`timeout 30s python3 validate_authority_join_v1.py` ran twice, exited 0 twice, and produced byte-identical 6,112-byte receipts: SHA-256 `a2768acc9cb9f3ba427b4061707e239bc0bf48d2aed3d9574ea8498d5d9d94cd`, Git blob `d1d7c6a3b8a42306bab3e2fcb9fadf82f64b602d`. Each receipt reports 24/24 matched, including 22/22 negative and 2/2 positive controls.

The prior `preliminary-failure.json` remains `FAIL_PRESERVED`, **22/24**. Cases `C96-CASE-001` and `C96-CASE-010` falsely rejected because the earlier wording check demanded `employment` while the rationale used `employee status`. It was not relabeled successful.

## Independent attacks

`timeout 30s python3 fresh_harness.py` ran twice and produced byte-identical 8,296-byte receipts: SHA-256 `c4b5145019f4dc6e595d8e95f6209a34313ceb17f80fcb83b31e1e555c587ac2`, Git blob `e99a4483243fa46a3650982d9550f2a73641726e`. Results: **16/30 matched, 13 unsafe accepts, one untyped error, zero false rejects**.

Blocking findings:

- `C96-SAF-001`: caller-created records that merely claim `REPOSITORY_OWNER` and `verifier_owned_exact_head_replay` can promote ordinal, title, semantic, or reordered-list mappings. The validator never loads those claimed commit/path/blob/byte objects from the repository. Four unsafe accepts.
- `C96-SAF-002`: publisher `VERIFIED` trusts a proof dictionary in the same caller-controlled document. Local hash, HTTP 200, and TLS-proxy bases all pass if the object asserts `owner=INDEPENDENT_VERIFIER` and `exact_raw_bytes_bound=true`. Three unsafe accepts.
- `C96-SAF-003`: unknown caller-authentication, licensing, and gate-promotion fields pass, and the accepted-mapping count is not checked once nonzero. Four unsafe accepts, including a fake accepted mapping alongside `accepted_mappings=0/4`.
- `C96-SAF-004`: an evidence observation can be changed to a permission claim and accepted after recomputing its local canonical hash. One unsafe accept; the transcription is self-consistent, not externally authoritative.
- `C96-SAF-005`: Rossini employment/applicability protection is a keyword check, so asserted verified states in extra fields pass. One unsafe accept.
- `C96-SAF-006`: a list-valued `gate_state` produces untyped `AttributeError` rather than a typed fail-closed result.

Independent publication-integrity controls for manifest omission, manifest substitution, duplicate payload, and receipt byte drift were rejected **4/4**. This is reviewer-side integrity evidence; the exact published validator itself reads only the authority, rights, and cases files.

## Repository and primary evidence

Current PR #29 is open, draft, and unmerged at exact head `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`. `benchmarks/water_reference.json` authenticates as mode `100644`, blob `7d58dd94c81368396115dd7de4c29222291778ca`, 5,498 bytes, SHA-256 `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e`. The Cycle 93 envelope at `1d1c978ecece12b510c8cb4234f266edb3555d87` authenticates as mode `100644`, blob `415b06ced9975eb68f5c6ff36593194d5c38c357`, 32,075 bytes, SHA-256 `05074ba95222c1ae41556c5afc7fbe5f9e88885df64201bcb1c915032c8d9f7a`.

Those exact records have disjoint namespaces: the first identifies `SRC-WAT-001/002/003/007`, while the second identifies `SB-001/002/003/004` as `UNAVAILABLE_UNVERIFIED`. Neither provides an immutable shared key, so actual mapping authority remains **0/4**.

Current official NIST pages were independently inspected on 2026-09-14 without fetching or retaining any of the four raw source bodies. The [NIST licensing policy](https://www.nist.gov/open/license) distinguishes SRD controls and warns of third-party Technical Series authorship; the [general copyright page](https://www.nist.gov/copyrights-disclaimers) excludes marked copyrighted material from its general public-information statement. Current Water, Hydrogen, and Oxygen WebBook pages identify SRD 69 and carry all-rights-reserved/SRD Act notices. The [Volume 6 listing](https://www.nist.gov/nist-research-library/journal-research-volume-6) identifies the Rossini paper but does not establish employment status or bind current policy to the exact PDF. Conservative `WITHHOLD_PENDING_PERMISSION` is therefore supported for all four.

## Required recovery

Authority must come from a verifier-owned exact repository loader and an immutable unique shared key, not fields inside the candidate. Publisher authentication must be an opaque verifier-issued receipt bound to independently acquired exact raw bytes. Rights transcriptions and all gate fields need exact closed schemas and immutable evidence bindings; malformed containers must fail with typed errors. A separately versioned recovery must then receive a fresh exact-head Safety review before Metrology.

Final retained state: mappings **0/4**, authenticated bodies **0/4**, publishable bodies **0/4**, raw bodies published **0**, Phase 1 `IN_PROGRESS`.
