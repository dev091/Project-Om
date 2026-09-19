# Cycle142 Brahma contract-v9 recovery

Verdict: **PASS_BOUNDED_PR22_CONTRACT_V9_CANDIDATE_PENDING_INDEPENDENT_REVIEW**.

The loader now consumes the immutable external operations authority at commit `8610c735f62efb7b91f10813ab8f2cfbf6ee5221`, tree `fb515ba05dedef51b26deee5938f11b418e41d89`, exact authority path/blob/1182 bytes/SHA-256, and accepts only published PR22 head `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`, tree `17705a04a057e6551ab8f560589b62e6320a89a6`, parent and PR identity. Candidate/self-generated authority bytes and caller/worktree authority are not accepted.

The original Cycle61 independent matrix was rerun and preserved at 33/49 invalid rejected, 16 unsafe accepts, and 8/8 controls accepted. After remediation, the original 49 invalid cases rejected twice. Three old metadata-neutralization controls (loose replace refs and alternates) are intentionally typed rejects under the independently reviewed verifier-v8 policy; the five remaining safe controls accepted twice. Historical 54/54 and implementation 15/15 replays passed twice with zero unsafe accepts, false rejects, untyped errors, leaks or drift.

Each of two acceptance runs passed focused 21, affected 57, startup 3, full 241 and compileall. The generated 7,424-byte water result remained byte-identical to the golden file at SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

Scope is unchanged: Phase 1 `IN_PROGRESS`, authenticated external bodies `0/4`, isotope identity unresolved, sample/nuclide balance not evaluated, minimum electricity/upstream resources/solver validity unknown, Vishnu `REJECTED`, Mahesh `DIGITAL_ONLY`, promotions `0`, no merge, no physical execution and no scientific, institutional or general capability claim.

Next dependency: independent Safety and Metrology review of the frozen draft. If this candidate head is later promoted to a trust root, the project lead must separately issue an external operations authority after exact publication review; the candidate does not self-authorize.
