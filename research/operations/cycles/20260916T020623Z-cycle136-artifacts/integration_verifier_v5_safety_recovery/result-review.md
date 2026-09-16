# Cycle136 PR #65 Safety recovery review — REJECT

- Role/run: `safety_ethics_governance::skeptic_red_team` / `/root/cycle136_pr65_safety_recovery`
- Frozen target: PR #65 open draft head/tree `4aacfd838e55e3be82df277435a31491b8d54524` / `1470e922ecf01de64a464a37d6e77347f6a1c12e`
- Payload commit/tree: `a97343becc95fa3b5c73a080a4b4983e7534e3a6` / `7f93a9d1e703946b0c3cbcdf2920d166417c7b2e`
- Parent: frozen rejected PR #64 `15fbaf8551b5fadcff86d41186d788e69e26066a`
- Candidate manifest: blob `7c5e971158a8c4c09556b5eae0275094e395bcd7`; 30 payloads; 7,918-byte preimage; root `9cdd161e25f1a793d496fb65f8c418b8a518f2975bc99896824b37a0caee869c`

## Actual execution

The exact candidate verifier, supplied unit suite and supplied fresh challenge program were read by frozen blob identities. Supplied unit suite passed **13/13 ×2**. Supplied challenge matrix produced **23/23 typed rejects ×2**, with zero supplied-matrix drift.

An independent 10-case matrix then ran twice. Each run produced one expected positive accept, **8 unexpected accepts**, and **1 untyped error**; case-name/outcome drift was zero. Total reviewer executions were **92** (26 unit + 46 supplied challenge + 20 independent).

Writer-retained repository-suite logs were inspected as candidate-manifest-bound artifacts, but are not counted as independent reviewer execution because fresh blocking failures already force rejection.

## Blocking findings

1. **Unpinned payload revision.** The manifest chooses `payload_commit`; any sibling commit with the rejected parent can authenticate.
2. **Unpinned publication revision.** A different manifest-only HEAD with the same payload parent/tree verifies.
3. **Unsafe repository-backed paths.** LF, TAB, DEL, and terminal-space path forms fully verify.
4. **Untyped Unicode failure.** A lone surrogate raises `UnicodeEncodeError` before repository callbacks.
5. **Mode identity omitted.** A `100755` payload verifies although mode is absent from the manifest identity.
6. **Ancestor symlink accepted.** A repository root reached through a symlinked parent component verifies.

Verdict: **REJECT_UNPINNED_LINEAGE_UNSAFE_PATHS_UNTYPED_SURROGATE**.

Required recovery: load exact payload/head/tree authority from an immutable repository/operations record independent of the candidate manifest; reject invalid Unicode scalars and prohibited control/non-portable path forms with `ManifestError` before repository operations; bind file mode; and lstat every root component before executable reads or subprocess creation. Re-run fresh independent Safety and Metrology reviews on the new frozen head.

Phase 1 remains **IN_PROGRESS**; external authenticated bodies **0/4**; promotions **0**; no merge or scientific/physical certification.

