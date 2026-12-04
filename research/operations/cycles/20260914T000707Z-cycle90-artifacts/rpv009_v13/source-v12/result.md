# RPV-009 v12 recovery-1 result

Decision: PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY

- Exact failed-v12 package authenticated: 78/78 manifest payloads + manifest + two byte-identical receipts = 81/81 files.
- Prior failure decision and three retained failure records remain unchanged.
- Retained v10: 120/120 twice; retained v11: 17/17 twice.
- Fresh matrix: 23/23; attacks 16/16; distinct controls 7/7.
- C88-CLEANUP-CDLL: typed fail-closed E_UNSUPPORTED_PLATFORM recognized as PASS_TYPED_CLEANUP.
- B01..B05: 5/5 locally closed pending independent Safety.
- Unsafe accepts: 0. False rejects: 0.
- Candidate replays: 7,926 bytes each, byte-identical, SHA-256 5898c1d76546b43ae6ed3d7f22cc78f023ad6963176059885799d7b83c81b1bc.
- Capability-failure stress: 256/256; descriptor delta 0.
- First recovery execution (22/23) is failed-preserved; the single permitted retry passed.

No scientific, operational, production, Vishnu, Mahesh, Safety, Metrology or freeze gate changes are claimed. RPV-009 remains OPEN_BLOCKING_OPERATIONAL; Safety remains REJECT; Metrology remains blocked.
