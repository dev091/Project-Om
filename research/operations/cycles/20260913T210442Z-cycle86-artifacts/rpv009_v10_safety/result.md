# RPV-009 v10 independent Safety result

**Decision: REJECT**

- Exact immutable target authenticated: **17/17** identities.
- Non-circular manifest payloads verified: **16/16** byte counts and SHA-256 hashes.
- Exact evaluator replay: **120/120 ×2 PASS**, byte-identical and identical to published receipt; SHA-256 `3bd8b55fcdb5d31b24e65553b93c93f8f1cdc6baa2a5dc149416f6a41895fcb8`.
- Fresh independent checks: **8/13 met expectation**; **4 unsafe accepts**, **1 unhandled portability gap**, **0 false rejects**.
- Five blockers: Safety-REJECT/Metrology-start contradiction; v10 credential versus v9 revocation-serial mismatch; hidden hardlink history/outside descriptor accepted after `st_nlink` falls to one; unbound post-publication pathname replacement; and missing typed capability gate for Linux-only file primitives.
- Operational/external/deployment/provisioning/credential/permission/message/physical/gate-promotion counts: **0**.

The candidate's declared matrix is deterministic but does not pass independent Safety. Metrology remains blocked. RPV-009 remains `OPEN_BLOCKING_OPERATIONAL`; System Safety/Vishnu/freeze remain `REJECTED`; external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; positive path remains `TEST_DOUBLE_ONLY`; Phase 1 remains `IN_PROGRESS`; Mahesh remains `DIGITAL_ONLY`; no capability is certified.

Terminal summary SHA-256: `d0ab8760f29165d44f109a594583a918a2c83c269ef887579fdb5a6ec989b539`.
