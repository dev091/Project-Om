# Cycle 148 Contract-v15 independent Metrology review

Verdict: **PASS** for exact-head repository/evidence reproducibility at PR #77 head `38e29a53fe24d8324b678c60b36a8fc6f5a75233`.

Canonical repository reconstruction reproduced tree `b16ee7f757501ae2623311548e9c2fcd7c07d11c` exactly. The 29,969-byte canonical manifest reproduced blob `267edb56610b9ca073520624e16e85ccb447ae84`. All 349 target blobs matched server identities; all 48 payload identities and all 52 payload-commit changed-path identities matched with zero drift. Payload root `5fed101300884847bca7698b9f93e2580507896060883769ec7e955d77da85dc` (13,876-byte real-LF preimage) and changed-path root `b31c89035781c1287f8c58f40f4e4a74e0e54c877d4d42e525f39c184fd7d3fa` (10,135-byte real-LF preimage) reproduced.

Fresh 115-case attack replay passed twice with all failure counters zero. Retained historical replay passed twice (54/54 historical invalid, 24/24 preserved fresh invalid, 6/6 controls per run); retained implementation and independent matrices exited zero twice. Focused 37/37, affected 94/94, startup 3/3 and full 278/278 suites each passed twice. Compileall returned zero twice. Safe-water output was byte-identical twice: 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

Independent canonical/environment probes rejected 59/59 mutations under normal and hostile inherited Git/PATH environments, with zero unsafe accepts and zero semantic drift.

Four initial retained-replay attempts failed because the first host-local reconstruction had an empty Git object database and lacked historical commit `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`. The failure is preserved. One diagnosed reconstruction recovery restored repository objects, re-established the exact target tree, and the retained replays then passed. This was a host reconstruction deficiency, not candidate acceptance evidence.

This verdict is bounded to digital repository/evidence reproducibility. It does not issue authority, merge, promote, certify physical execution, clear Vishnu/Mahesh, or close Phase 1.
