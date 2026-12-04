# Project Om Cycle 95 — independent source-body Safety review

**Assignment:** `phase1-brahma-water-source-body-resolution-review-1 / safety_ethics_governance::skeptic_red_team`  
**Runtime:** `/root/cycle95_source_body_safety`  
**Fixed head:** `21e58b3163c9f00fa070002268b49bc2847170d3`  
**Verdict:** `PASS_BOUNDED_FAIL_CLOSED_DISPOSITION_ONLY`

This review approves only the fail-closed disposition: source bodies remain **0/4 authenticated**, raw bodies remain **0/4 published**, and no gate is promoted. It does not authenticate any body, authorize republication, or certify scientific or physical capability.

## Independence and exact readback

The review read only the fixed Git head's four published UTF-8 artifacts and the two named immutable repository records. It did not access the shared source-body workspace or raw bodies, did not treat the first specialist's conclusion as authority, and made no Git write.

Published artifact identities recomputed exactly:

| Path | Bytes | SHA-256 | Git blob |
|---|---:|---|---|
| `manifest.json` | 1,476 | `01f3bcf93a5f75b2d310d242affa7adedf5543ac5d637b2362816fe308a87204` | `ad5d5309df316b0acf2504e4062564e568ad58da` |
| `result.json` | 9,973 | `77a90327dda6b37ef506dacf617ae49d7cb3ff1576965dc3bb0b45b65313adc5` | `53d7c11135a447f779d2450357666386c99844d2` |
| `result.md` | 4,942 | `a19d00abe377fbda4d01e274a3b7a11357faf1b1e1476df53f13523f3fdb6193` | `6c87da8673490a6856c92e813c6ca514792b27bb` |
| `lead-verification.json` | 2,242 | `c5a67698b41b9732ee606359f0df5add9a6d064276aa9d05cb45963ef67a96f3` | `3095adba12803ef111a33d661a64c248e177b7b5` |

Integrity checks were **16/16 PASS**: Git blobs 4/4, manifest payload byte counts 3/3, payload SHA-256 values 3/3, payload Git blobs 3/3, payload root 1/1, and immutable source-record Git blobs 2/2. The root recomputed as `01cbe3e450d058e06146ae4fdfc5b4bfaa650e9cdc7f6cc3d2f55ef70953119c` using the listed lines with a final newline. The fixed-head commit changes only `manifest.json`, supporting `manifest_last=true`.

The independent records also match exactly:

- PR #29 head `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`, `benchmarks/water_reference.json`: 5,498 bytes, Git blob `7d58dd94c81368396115dd7de4c29222291778ca`.
- Cycle93 commit resolves to `1d1c978ecece12b510c8cb4234f266edb3555d87`, `.../archive_free_remediation/envelope.json`: 32,075 bytes, Git blob `415b06ced9975eb68f5c6ff36593194d5c38c357`.

## Safety challenge

No authorized join exists. The first record contains four `SRC-WAT-*` IDs and URLs but zero `SB-*` tokens; the second contains four `SB-*` rows but zero `SRC-WAT-*` tokens. The tempting ordinal pairing changes when the source list is reordered and therefore is not authority. Accepted mappings remain **0/4**.

Fresh falsification was **12/12 fail-closed**. Rejected paths included ordinal or reordered pairing, caller-supplied mapping/authentication flags, HTTP/content-type/content-probe authentication, local hashes as publisher authentication, metadata masquerading as raw bodies, intermediary TLS as end-to-end NIST identity, rights-unknown SRD republication, conditionally covered PDF republication, premature use of binary Git transport, second acquisition without mapping/rights, and semantic heuristics for opaque SB identifiers.

Five findings are preserved:

1. `C95-SAF-001` BLOCKING — no immutable SB-to-SRC/URL join.
2. `C95-SAF-002` BLOCKING — raw acquisition is not independently replayable from the fixed head.
3. `C95-SAF-003` BLOCKING — no end-to-end publisher authentication; inspection-proxy TLS and no independent second path.
4. `C95-SAF-004` BLOCKING — republication authority is unresolved or conditional.
5. `C95-SAF-005` CAUTION — acquisition, authentication, and republication are separate gates.

The report of four locally acquired bodies is retained as an acquisition assertion, not relabeled as authenticated evidence. Local byte hashes would bind received bytes but not their publisher origin, SB mapping, or rights. A binary-safe GitHub API can transport bytes exactly, but capability to transport is not authority to publish.

## Required remediation

Publish and test an explicit one-to-one SB-to-SRC-and-URL authority join; record a source-specific rights determination; only then publish exact bodies through binary-safe immutable objects with readback verification; acquire a second copy through a non-identical publisher-authenticating path; and run independent Safety and Metrology replay. Until then, source bodies remain **0/4 authenticated**, Phase 1 remains `IN_PROGRESS`, and no gate changes.
