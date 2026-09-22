# Cycle 292 — PR #240 typed dispatcher independent safety rejection

- UTC cycle ID: `20260922T003747Z-cycle292-typed-dispatcher-safety-rejected`
- Task: `P1-I01`
- Actual specialist: `safety_ethics_governance::skeptic_red_team`
- Runtime: `/root/cycle292_typed_dispatcher_safety_review`
- Frozen PR #240 head/tree: `8187a1dc0b28f96456b864a5c00adb826c3e3a3a` / `7486544a5f8bf37bac2eeff690cda994662064a0`
- Verdict: `SOURCE_TRIGGER_SEMANTICS_REJECTED`
- Operational state: `BLOCKED_NO_DISPATCH`

Published exact-byte controls passed (`12/12`, validator, compile), but the independent matrix rejected only `52/68`; `16` mutations were false accepts. The critical defect is a checkout-boundary trust loss: after the reviewed main-branch verifier/finalizer bytes are authenticated, the workflow checks out the candidate and later invokes the same relative module paths from candidate-controlled bytes. Candidate authority does not require those module identities in its closure.

Generic CI run `35671643891` passed `53/53`, but checked out synthetic merge `6bbeefc03f181cb7f6a781e72b673a890a8b534e`, not the frozen head. Dispatcher authority is absent (`404`), branch protection is unprovable (`403`), and PR #240 remains draft/unmerged. No dispatch, merge, authority publication, permission change, deployment, or external action occurred.

Next: fresh successor preserving authenticated verifier/finalizer bytes across checkout, binding them into candidate closure, forbidding provenance reassignment, and adding all 16 regressions before another independent exact-head review.

Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
