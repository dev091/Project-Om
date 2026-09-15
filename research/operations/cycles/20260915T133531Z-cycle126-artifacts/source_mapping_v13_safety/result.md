# Cycle 126 PR #55 mapping v13 independent Safety review

Verdict: `REJECT_BOUNDED_PORTABLE_AUTHORITY_PATH_FAILURE`

- Actual specialist: `safety_ethics_governance::skeptic_red_team`; runtime `/root/cycle126_pr55_safety`.
- Frozen target authenticated: PR #55 head `496535934638c168f0ff3da978c2b9ebf1912019`, tree `44f9051c2d6716b1abbf7f7164feb50e22e36660`, manifest blob `484ec3b8655d5444c8744d8ba88263a5cc1e97b6`.
- Authorized GitHub readback matched all `24/24` manifest Git blobs. Independent local recomputation matched all byte/SHA-256/blob identities, the stored 6,211-byte exact UTF-8 path-sorted preimage, and root `bfad9f1dcec6e7b4a34486099aba4d66f6fb6e90c3260468f6b3daf1dec50ec6`.
- Implementer v13 suite replay: `12/12 x2`; retained Safety: `339/339 x2`; repository gate: `101/101 x2`; compileall PASS.
- Fresh expanded matrix: `133 x2`; per run `113` matched and `20` unsafe accepts. False rejects, untyped errors, attacker-controlled hash/equality/callbacks before typed rejection, wrong-type hashes and FD delta were all `0`. The two normalized receipts were byte-identical, so outcome/classification/output drift was `0`.
- Cycle 125 `str`-subclass and equal-hash/equality attacks are fixed: every required key position rejected before target-side attacker callbacks. Exact dict/list/container and hostile value tests also failed closed with typed errors.
- `C126-SAF-001` (MEDIUM): `_validated_path` accepts non-portable authority paths: four drive/colon forms, nine Windows-reserved-name forms, four trailing-dot/space forms and three DEL/C1/bidi-control forms. These can be illegal or aliasing on supported filesystems, contradicting the repository's retained portable authority-path policy.
- The first `114 x2` fresh run is preserved separately: it found the initial `C:/host/path` unsafe acceptance. The matrix was expanded once to bound adjacent variants; no target code changed and no failed receipt was overwritten.
- Required remediation: reject control and bidi characters, colon/drive forms, case-insensitive Windows device-name segments and segments ending in dot/space before canonicalization; retain exact key/callback checks and rerun frozen-head Safety and Metrology reviews.

This rejection is bounded to portable path validation. It does not reverse the corrected exact-key call order or exact root reproduction. It does not authenticate or publish missing external source bodies, merge/promote any gate, certify scientific capability or complete Phase 1. Acquisitions and authenticated bodies remain `0/4`; Phase 1 remains `IN_PROGRESS`.
