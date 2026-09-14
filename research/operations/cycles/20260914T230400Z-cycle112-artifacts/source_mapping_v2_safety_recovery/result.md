# Cycle 112 independent Safety recovery — PR #40

Verdict: **REJECT_NUMERIC_JSON_TYPE_CONFUSION**.

Target authentication succeeded for exact PR #40 head `1125993aa5325835932ef1fd398b9b7355ebda88`: payload commit `ab1f10da616c41f5dd6d09fecf59707b42ef51b9`, final tree `c33043a471b5f826b0df02ada9491a43c719acbc`, manifest blob `80b9063a0b49d81ef0ea4ff7a0207f824c49a527`, all 14/14 payload identities exact, and root `70b5ce276b3afc9e7e684623aed0e0e3dcb4d49d4c1cb8eb7dd2b3dabb0c05bb` independently recomputed exactly. The prior platform-filtered review attempt remains a failed zero-test/zero-finding lifecycle record; this recovery does not relabel it.

Replay passed: focused 54/54 attack/control cases twice, retained Cycle 111 Safety 17/17 twice, and repository gate 57/57 once. Fresh independent QA ran 217 cases twice with byte-identical receipts. Per run it produced 5 unsafe accepts, 0 false rejects, 0 untyped errors, and FD delta 0.

`C112-SAF-001` (MEDIUM): exact gate and retained-failure typing is bypassed by Python numeric equality. `gate_promotions=false`, `raw_bodies_published=false`, `gate_promotions=0.0`, `raw_bodies_published=-0.0`, and `retained_failure.cycle=95.0` all validate because whole-dictionary equality treats these values as their required integers. The tested values do not numerically promote a gate, but non-canonical authority records can pass and create ambiguous signed/provenance representations.

Required recovery: reject JSON floating tokens globally or enforce exact per-field types for every gate and retained-failure field. Replay the frozen 217-case holdout twice with zero unsafe accepts, false rejects, untyped errors, FD growth, or outcome drift before a new exact-head Safety review.

Institutional mapping remains 0/4 pending review. First acquisition, independent second acquisition, and authenticated source bodies remain 0/4; raw publication and promotions remain 0; Phase 1 remains `IN_PROGRESS`. Metrology must not start against this rejected head.
