# Cycle 71 External-Authority Readiness Metrology Recovery Review

## Bounded disposition

`PASS_BOUNDED` for recovery-bundle integrity, exact Cycle 70 artifact authentication, and deterministic readiness-matrix reproduction only.

The Cycle 70 numerical and structural findings reproduce without amendment. The rejected Cycle 70 evidence bundle is not retroactively accepted: its published manifest remains stale for `reproduction.json`. This recovery creates a distinct, self-consistent bundle and preserves that prior rejection.

This Metrology result cannot clear or override Safety. The Safety track's controlling `REJECT` remains in force. No external authority is deployed or verified, the positive path is test-double-only, four source bodies remain `UNAVAILABLE_UNVERIFIED`, provisioning and real-authority gates remain closed, Phase 1 remains `IN_PROGRESS`, all prior rejections remain in force, and no scientific, physical, production, or capability certification is made.

## Frozen identities

- Recovery runtime: `20260913T075509Z-readiness-metrology-recovery`
- Task: `phase1-brahma-water-external-authority-readiness-1-review-recovery-1`
- Team/role: `metrology_verification::reproducibility_reviewer`
- Repository: `dev091/Project-Om`
- Operations ref: `refs/heads/om-research-operations`
- Frozen operations source: commit `22528d914f313b5cb9db6bada644031d32d68c75`, tree `7561cba117722d40a08b162630e368aed4455211`, state blob `b48335cd685e65795eee6f59a75e0cbda530454b`
- Frozen readiness publication: commit `1575bc89386b2427c249c3f6950068f1727d02d6`, tree `4d7de1e1fea2ef3e57039ab16db5a20891cbcf7e`
- Frozen PR29 target: head `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`, tree `a04dfcd2a47b10b0bd5d232f5a9bb644859fb906`, sole parent `88f0617d4c6bed4fe08c279a6e823f4cc19a480c`
- Lead integrity report: blob `97f8677ec39b0367c0eadfa92d7df6499a4ba4db`

The authenticated GitHub connector resolved all three exact commit IDs. Exact-path reads at the frozen source and publication commits returned the stated state and artifact blob IDs. Direct blob reads independently returned the Cycle 70 review, actual reproduction, result, stale manifest, source state, and lead integrity report blobs. The shared local copies then reproduced the byte counts, SHA-256 digests, and Git blob IDs below. No mutable branch position was used as evidence.

## Cycle 70 Metrology artifact authentication and stale-manifest finding

Artifact root at source commit `22528d914f313b5cb9db6bada644031d32d68c75`: `research/operations/cycles/20260913T070402Z-cycle70-artifacts/readiness_metrology/`.

| Path | Bytes | SHA-256 | Git blob | Authenticated exact-path blob | Result |
|---|---:|---|---|---|---|
| `metrology-review.md` | 8,133 | `2cabee860fbf02a8fc19632173a72f4e2f3afab36f9cdcf27b3c21d438c055cb` | `faf3dc683e73f81c06c0e7337f8293c513282e34` | same | match |
| `reproduction.json` | 3,322 | `5342beb3d4be7fdf5bfb9c7609b494081b935adcf5ca3b4f634fc7c103a4c405` | `e2465a706c8f1b3600d1973baf3649625c38589a` | same | match |
| `result.md` | 2,192 | `a3363e050aaf3e5326befacc00fc900075f6107abe16b71bb1c2ad86f44d14b1` | `040691e0194561dee371abf4651005c18bba8cac` | same | match |
| `artifact-manifest.json` | 3,024 | `112570bdfa4cdcd74caad04d2f80990fc11a2abd7277b155aa81661499df458a` | `ac720a7428fd5007dfc6aa3c94f2d5c6c45c2798` | same | authenticated but stale |

The stale manifest declares `reproduction.json` as 7,452 bytes, SHA-256 `d2bb6af001e841836a78cd36f640bff11e9923b57d943d0d34b31bfa146fa4ab`, Git blob `1be57332e77308c393c840f08c6238ae2f1b54bf`. The actual authenticated file is 3,322 bytes, SHA-256 `5342beb3d4be7fdf5bfb9c7609b494081b935adcf5ca3b4f634fc7c103a4c405`, Git blob `e2465a706c8f1b3600d1973baf3649625c38589a`. Thus the original bundle verifies only 2/3 manifest payload entries, exactly as the lead integrity report records. This is the sole recovery difference: the Cycle 70 computations remain reproducible, while the Cycle 70 manifest is rejected.

## Frozen readiness publication authentication

Artifact root at publication commit `1575bc89386b2427c249c3f6950068f1727d02d6`: `research/operations/cycles/20260913T070402Z-cycle70-artifacts/external_authority_readiness/`.

| Path | Bytes | SHA-256 | Git blob | Local/remote result |
|---|---:|---|---|---|
| `external-authority-readiness.v1.md` | 29,781 | `97bd97e2f11d8d405a24fe0dafc587039395a0c3260f129a787b53de0b86eb42` | `92e878c62c554346bbf3cd1a902b9e46f814591e` | match |
| `external-authority-readiness-matrix.v1.json` | 23,029 | `af2e69cf07d953d78354f33ea64e6662f7f117afec1556bbec25fe54925c879c` | `065288962c3d4b76309afc2026a91bdfc7de4da3` | match |
| `result.md` | 4,362 | `5de941ffaf25b18250fd3d334856bb8294f5195240cf84c3cf774503c5b4a1e6` | `d1e11f5772146b331c9773a0f5e3b3b3bc9d5fcc` | match |
| `artifact-manifest.json` | 2,330 | `f02a4a1de7ae8b234dbd998210f8ca1892101037f61c6466e8c3fbf7c626431c` | `a514c1ccc0b965b16c33a6fd2c64ca1dc5b44d4c` | match |

All 4/4 publication artifacts match authenticated commit-path blob IDs and independently measured local bytes, SHA-256, and Git blobs. The publication manifest's 3/3 non-self payload bindings verify; the manifest itself matches its separate binding.

## Independent deterministic reproduction

The exact matrix was parsed through two independent implementations:

1. Python 3.12 `json` with `object_pairs_hook` duplicate-key rejection, schema/type/vocabulary checks, recursive key sorting, compact separators, UTF-8, Unicode unescaped, and no terminal newline.
2. Node.js 24 with a custom recursive-descent JSON parser that rejects duplicate keys and trailing data, followed by an independent projection and recursive-key canonicalization.

Both parses succeeded and independently produced:

- raw matrix: 23,029 bytes; SHA-256 `af2e69cf07d953d78354f33ea64e6662f7f117afec1556bbec25fe54925c879c`; Git blob `065288962c3d4b76309afc2026a91bdfc7de4da3`;
- canonical matrix: 20,582 bytes; SHA-256 `7e16db757502ed08dc431e63178af8bf5060929770d608635b9d194f3a44a946`;
- 23 requirement rows and 23 unique, exactly ordered IDs `EA-001` through `EA-023`;
- zero duplicate JSON keys and zero schema/type/vocabulary errors;
- 74 required-evidence items, 13 available-evidence items, and 10 rows with no available evidence;
- gate phases: 13 `REQUIRED_PRE_PROVISION`, 10 `REQUIRED_DURING_AUTHORIZED_VERIFICATION`;
- statuses: 9 `REQUIRED_PRE_PROVISION`, 6 `REQUIRED_DURING_AUTHORIZED_VERIFICATION`, 4 `BLOCKER_SOURCE_OR_RISK_DECISION`, and 4 `DEMONSTRATED_TEST_DOUBLE_ONLY`;
- 0/23 requirements passing a provisioning or real-authority verification gate.

The requested 21/21 coverage areas remain present: trust boundary; identity; authorization/authentication; transport; monotonicity; rollback; replay; revocation; rotation; availability; clock; nonce; process binding; audit; retention; recovery; threat assumptions; verification campaign/tests; acceptance evidence; falsification; and operator responsibilities. Protocol, ambiguous post-commit outcomes, build/supply chain, and scope preservation are additional explicit rows.

## Reconciliation and limits

No difference was found between the Cycle 70 claimed matrix counts/digest and this independent reproduction. The only discrepancy is the already-rejected stale binding for Cycle 70 `reproduction.json`. The new recovery manifest is generated only after this review, the new `reproduction.json`, and the new `result.md` are final.

This is not a Safety pass, readiness-contract acceptance, provisioning authorization, deployment authorization, real-authority verification, production-trust approval, PR acceptance, Phase 1 completion, CI/freeze approval, or capability certification. Missing evidence remains missing. No GitHub, operations state, source, PR, main, deployment, credential, permission, message, external-service, or physical-system write was performed.
