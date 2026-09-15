# Cycle 120 source mapping v8 candidate result

Verdict: `PASS_BOUNDED_MAPPING_ONLY_V8_CANDIDATE_PENDING_FRESH_INDEPENDENT_REVIEWS`

- Actual specialist: `scientific_computing::computational_scientist`; runtime `/root/cycle120_mapping_v8`.
- Execution source: `a43eafd7123816e5dd9349097c48d302f6d581c6` / tree `5db8abe265cf5705b46937c61e40bb5aef4b250c`. Evidence payload: `2c1af53da74a1eb53be6aaf79e447660e889b601` / tree `d4e68c28f98b8f01268b6de8106b3d92ccf4eba6`.
- C120-SAF-001 is remediated by recursive post-decode rejection of every Unicode surrogate code unit in JSON keys and values, including nested containers. Valid supplementary scalar U+1F600 remains accepted.
- Corrected historical PR #49 accounting is repository gate `63/63 x2`, core `2182`, combined `2714`. This v8 checkout has repository gate `65/65 x2` after two added regression methods.
- Frozen Cycle 120 Safety replay: `260/260 x2`; Unicode scalar focus: `19/19 x2`; bounded total: `3272` successful executions.
- Unsafe accepts / false rejects / untyped errors / wrong-type hashes / FD delta / outcome drift / classification drift: `0/0/0/0/0/0/0`.
- Deterministic frozen Safety receipt SHA-256: `78520e0bf20ed86fcb1afa7020c5651d9e5906baf2ceb58582af594f930e90e2`; focus receipt SHA-256: `94c2968d36b3a79d132a4086b284251448a637c25380ed9e93193f8cd25e3500`.
- Evidence root: `07bbd7a396c188a52143d0b494913a2a6f02b15114684df73dfa93f80eafecb0` over `62` sorted repository identities and `16165` preimage bytes.

This is a draft mapping-only software candidate. PR #49 remains rejected. Fresh independent Safety and Metrology reviews of the final v8 head are required. Source acquisitions, authenticated source bodies, and raw publication remain `0/4`, `0/4`, and `0`; Phase 1 remains `IN_PROGRESS` and no gate is promoted.
