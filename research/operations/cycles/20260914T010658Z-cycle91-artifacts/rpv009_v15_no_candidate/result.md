# Project Om RPV-009 v15 recovery result

Decision: **NO_CANDIDATE_SOURCE_AUTHENTICATION_FAILED**

- Runtime `20260914T012748Z-rpv009-v15-recovery` executed as `scientific_computing::computational_scientist` from `2026-09-14T01:27:48Z` through `2026-09-14T01:29:26Z`.
- Mandatory independent pre-work authentication failed closed on the exact v14 publication commit `d51691a536ea07a3949925ed4242dbb219d2ef0c`.
- Manifest blob/SHA-256 `97b33baa67fa1a025ee0d35578ed940016f25e2a` / `5ffd55b7ee9c23b90055c850621562f7697d21f14c189d12b9e3d8ef73f0fecf` declares `source-v13.tar.gz` as 188,903 bytes / blob `c799acb9…`; the exact Git tree reports 344,935 bytes / blob `431cf346…`.
- The same manifest declares `source-safety.tar.gz` as 209,929 bytes / blob `68fc2d7c…`; the exact Git tree reports 382,395 bytes / blob `2829ae50…`.
- The source-auth verifier failed closed twice with exit codes 1/1; outputs were byte-identical, 437 bytes each, SHA-256 `88363699f126817fb3af4855d7a825a5037abf9bc2c4e95c80906499d9ff26e6`.
- The Cycle91 Safety package at `702e6cc9f0c41c4fb4141611a5dba4c05151d4ec` is repository-metadata consistent 15/15, but its upstream v14 exact-target authentication was false. Its **REJECT** and `C91-SAF-001..006` findings remain preserved; it is not valid acceptance evidence.
- No retained suite or v15 regression was executed, and no v15 candidate was created. Doing so would consume an unauthenticated source package and manufacture continuity.

Prior platform-filtered and harness-development failures are preserved without relabeling. Phase 1 remains `IN_PROGRESS`; RPV-009 remains `OPEN_BLOCKING_OPERATIONAL`; Safety, Vishnu, and freeze remain rejected; Mahesh remains `DIGITAL_ONLY`; source bodies remain 0/4 verified; external authority remains undeployed/unverified; Metrology remains blocked.

Next: publish an immutable binary-safe integrity recovery whose manifest exactly binds the actual archive bytes and Git blobs. A new runtime must authenticate that envelope before v15 remediation, independent Safety, or Metrology.
