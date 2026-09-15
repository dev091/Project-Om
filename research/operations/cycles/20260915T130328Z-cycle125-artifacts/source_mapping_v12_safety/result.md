# Cycle 125 PR #54 mapping v12 independent Safety review

Verdict: `REJECT_BOUNDED_EXACT_KEY_TYPE_AND_TYPED_ERROR_FAILURE`

- Actual specialist: `safety_ethics_governance::skeptic_red_team`; runtime `/root/cycle125_pr54_safety`.
- Frozen target authenticated: PR #54 head `39a7ac30dac1d4c0873a1290ed71d7f7de7c0ae9`, tree `171392e8a997770fefb62835c6720b6868e09297`, manifest blob `87eb94371522564fadea33584f09ce0fa57e4c36`.
- All `17/17` manifest identities matched exact Git blobs, byte counts and SHA-256 values. The independently regenerated 4,378-byte path-sorted preimage exactly matched the stored preimage and root `22e8d1c18357d86eceab25ed87facf5fa81c633b7bf6925c29bd87b8e57d6706`.
- Implementer v12 suite replay: `10/10 ×2`. Retained Cycle 124 Safety replay: `339/339 ×2`; unsafe accepts / false rejects / untyped errors / FD delta: `0/0/0/0`.
- Fresh matrix: `148 ×2`. Per run: matched `140`, unsafe accepts `4`, false rejects `0`, untyped errors `4`, wrong-type hash calls `0`, FD delta `0`. Outcome and classification drift were `0/0`; normalized receipt SHA-256 was `f491c3f1…` in both environments.
- `C125-SAF-001` (HIGH): replacing any required entry key with an equal `str` subclass is accepted and silently canonicalized. Four of four probes crossed the exact-key boundary.
- `C125-SAF-002` (MEDIUM): an equal-hash key whose `__eq__` raises causes an untyped `RuntimeError` during the pre-type `frozenset` comparison. Four of four probes escaped `EvidenceRootError`.
- Required remediation: iterate keys first and require `type(key) is str` before any set/equality operation or required-field lookup; then rerun these exact probes plus fresh review.

This rejection is bounded to the v12 evidence-root input boundary. It does not reverse the exact root correction or the retained accounting behavior. It does not authenticate or publish source bodies, promote a gate, certify scientific capability, or complete Phase 1. Acquisitions and authenticated bodies remain `0/4`; Phase 1 remains `IN_PROGRESS`.
