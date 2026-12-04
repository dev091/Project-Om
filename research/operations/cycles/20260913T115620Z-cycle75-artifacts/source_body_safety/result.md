# Result — independent Safety review of source-body protocol v1

Decision: `REJECT`.

The exact target publication at commit `95153b3cfdcc1176d1d0352bdcae177bce9ce2ce`, tree `7b54aa6a37ed5a90c53072d998f9d15362aef599` was authenticated: publication identity 1/1, directory files 5/5, regular mode `100644` 5/5, byte counts 5/5, SHA-256 values 5/5, Git blobs 5/5, manifest payload bindings 4/4, and strict JSON parses 3/3.

All 20 requirements and 16 retained negative controls were challenged. Requirement disposition is 1 adequate, 5 partial, 14 blocked. Retained controls produced 12 safe rejects and four unsafe/ambiguous acceptance paths. The fresh matrix exercised 38 cases across every assigned category: 16 safely rejected and 22 unsafe accepts or ambiguous promotions. Fifteen blockers remain, primarily undefined URL/redirect canonicalization, HTTP framing, proxy/trust-store provenance, capture TOCTOU, unbounded decoding, loose semantic validation, divergent-body normalization, false independence, unauthenticated review order, caller-asserted rights, incomplete publication identity, prose-only status promotion, and non-monotonic revocation.

No external bytes were acquired. Exact bodies authenticated: 0/4. Promotions: 0. `SRC-WAT-001`, `SRC-WAT-002`, `SRC-WAT-003`, and `SRC-WAT-007` remain `UNAVAILABLE_UNVERIFIED`.

Required next action: publish source-body protocol v2 resolving all `C75-SBP-001` through `C75-SBP-015`, add executable regression fixtures for all unsafe cases, and obtain a new independent Safety review before Metrology.

Retained gates: system Safety `REJECT`; `RPV-009` `OPEN_BLOCKING_OPERATIONAL`; Phase1 `IN_PROGRESS`; Vishnu/freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; capability `NONE`.
