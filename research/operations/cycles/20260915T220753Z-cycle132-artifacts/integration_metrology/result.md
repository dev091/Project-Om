# Cycle 132 PR #61 independent metrology review

## Verdict

`PASS_BOUNDED_EXACT_HEAD_REPRODUCIBILITY`

The frozen draft PR #61 head `1afbbb64b13bfd4c1859b31a9cb4c07478b2029b` and tree `2f94fe8b4108f5e7dcdf127402482eee818f886b` independently reproduce the claimed software/evidence integration. This verdict applies only to that immutable head.

## Independent Git and selection authentication

- GitHub's Git objects bind the head to result commit `4dd1dd25…`, then payload commit/tree `47123369…` / `47f9fdff…`.
- The payload's ordered parents are exactly PR3 `d2800e79…`, PR60 `b633ec26…` and PR48 `60e92f7e…`. PR3 itself binds exact PR1 `934fc019…` and PR2 `5bdfbc6c…` parents.
- All **233/233** source-map entries were recomputed against authoritative source trees and the payload tree: PR3 **101**, PR60 **108**, PR48 **24**. Blob, mode, bytes, source commit/tree and `identical_in` mismatches were all **0**. Duplicate paths, unsafe paths and order failures were **0**.
- The final tree has 255 blobs: 233 source-mapped, 21 manifest-covered candidate payloads and the self-excluded manifest. Unbound extras were **0**.

## Evidence-root reproduction

All **21/21** payload identities matched exact bytes. The independently reconstructed compact path-sorted preimage is **5,564 bytes** and hashes to `5cf9e7abafc4b66cdee6ec92b5149b3f32e1c95cd7e8e5dfa57cf483dbc93bff`.

Fresh adversarial checks confirmed that identity mutation changes the root, input reordering preserves the canonical sorted root, and duplicate paths, traversal paths and boolean byte counts are rejected.

## Fresh execution

Two isolated checkouts independently produced exact target tree `2f94fe8b…` and ran with separate Python 3.12.14 virtual environments:

- focused trust/workbench/integration: **88/88 ×2 PASS**;
- root-contract v4: **26/26 ×2 PASS**;
- startup: **3/3 ×2 PASS**;
- full repository: **358/358 ×2 PASS**;
- compileall: **exit 0 ×2**.

The claimed total reconciles exactly: `(88 + 26 + 3 + 358) × 2 = 950`. Count contradictions and untyped execution failures were **0**. A separate hash-seed/timezone/locale matrix passed **41/41 ×2** with identical normalized case order and outcomes.

## Boundaries

This pass does not authenticate missing external source bodies (**0/4**), promote or merge the candidate (**0 promotions**), certify scientific or physical capability, or clear Vishnu/Mahesh gates. Phase 1 remains **IN_PROGRESS**.
