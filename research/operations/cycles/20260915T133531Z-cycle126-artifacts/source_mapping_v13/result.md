# Cycle 126 mapping v13 result

Verdict: `PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEW`

- Actual specialist: `scientific_computing::computational_scientist`; runtime `/root/cycle126_mapping_v13`.
- Frozen base: PR #54 head `39a7ac30dac1d4c0873a1290ed71d7f7de7c0ae9`, tree `171392e8a997770fefb62835c6720b6868e09297`, manifest blob `87eb94371522564fadea33584f09ce0fa57e4c36`.
- v13 validates every raw entry key with `type(key) is str` before frozenset construction, equality, required-field lookup, or any target-side hash.
- Cycle 125 findings reproduced and remediated: four `str`-subclass-key probes and four equal-hash hostile-key probes rejected as `EvidenceRootError: ENTRY_KEY_STRING_REQUIRED`; target-side wrong-type hashes and hostile equality calls were `0/0` in both environments.
- PR #54 root contract preserved in both environments: `17/17` identities, 4,378-byte preimage, root `22e8d1c18357d86eceab25ed87facf5fa81c633b7bf6925c29bd87b8e57d6706` exact.
- v12 controls `10/10 x2`; v13 unit suite `12/12 x2`; boundary `8/8 x2`; retained mapping `3,328/3,328` executions and `4,014/4,014` assertions per runner x2; retained Safety `339/339 x2`; repository gate `101/101 x2`; compileall PASS.
- Unsafe accepts, false rejects, untyped errors, wrong-type hashes, hostile equality calls, FD delta, outcome/classification/output drift: all `0` after recovery.
- One bounded setup recovery is recorded: two parallel validator environments initially found an incomplete local PR #54 materialization and stopped before target execution; exact authenticated payload files were restored, then one recovery per environment passed. No result was hidden.
- Root-covered payload: `24/24` entries, 6,211 bytes, SHA-256 `bfad9f1dcec6e7b4a34486099aba4d66f6fb6e90c3260468f6b3daf1dec50ec6`.

This is a reviewable digital candidate, not independent acceptance. It does not authenticate or publish missing external source bodies, merge/promote a gate, certify scientific or institutional capability, or complete Phase 1. Acquisitions and authenticated bodies remain `0/4`; raw publication and promotions remain `0`; Phase 1 remains `IN_PROGRESS`.
