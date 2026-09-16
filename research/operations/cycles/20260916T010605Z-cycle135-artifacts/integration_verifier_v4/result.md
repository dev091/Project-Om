# Cycle135 integration verifier v4 evidence publication — bounded candidate

Verdict: `PASS_BOUNDED_PUBLICATION_CANDIDATE_REQUIRES_INDEPENDENT_SAFETY_AND_METROLOGY_REVIEW`.

The frozen PR #63 rejection is preserved. Its exact manifest failure was reproduced: invalid JSON from a trailing literal `\\n`, zero of 26 declared Git blob identities matching the frozen tree, and a literal-backslash-n payload root instead of the declared one-byte LF framing. The independently corrected PR #63 LF root remains `cbaa935af3512255320b52888ef46fd3f8aa0677308a696a6d48faf860a1536b` over 6,869 bytes.

Verifier-v4 publication builds a valid single JSON value, takes Git blob identities from the exact frozen payload tree, computes byte counts and SHA-256 over read-back bytes, and hashes compact sorted records with exactly one LF byte per record. Eight publication regressions passed twice (16/16); compileall exited zero.

This successor changes evidence-publication artifacts only. The exact verifier-v3 implementation remains unchanged from parent `67ceb3a4ff378f48a47e713f5692b12e3fdb3a68`; its Cycle134 988/988 functional replay is retained as lineage evidence, not claimed as a new Cycle135 execution. The specialist runtime did not expose an authenticated repository checkout, so full-suite reexecution is explicitly pending independent exact-head review.

Phase 1 remains `IN_PROGRESS`; authenticated external bodies remain `0/4`; promotions remain `0`; no merge, deployment, external message, paid API, or physical execution occurred.
