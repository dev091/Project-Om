# Cycle 86 Safety evidence-publication recovery

Task: `phase1-cycle86-safety-publication-integrity-recovery-1/safety_ethics_governance::skeptic_red_team`

Scope was read-only exact-GitHub authentication plus bounded offline replay. No repository write, external authority call, deployment, provisioning, credential access, permission change, external message, physical action, gate promotion, or downstream Metrology run occurred.

## Preserved failure

The Cycle 86 lead integrity record is accepted as a real failure: after each original specialist finalized its manifest, lead verification reran the reviewer verifier and regenerated the reviewer fresh-checks payload. The published fresh-checks Git blobs therefore differ from the hashes frozen in the original manifests. This recovery does not relabel either failed publication accepted. It authenticates the currently published bytes and creates a new, non-circular envelope after fresh independent replay.

## Exact GitHub authentication

- Operations target commit `2f704576fedee4bc0db3076debf85241c62ef1e5`; state blob `406cdad1acef3ad9798fd9ddf1dbfe685255724b`.
- Lead failure record commit `84a5a4c80d1ea595dfe99dbb482bab0f45304b95`; record blob `7bd9ba5237e431daaf341099ec59af849b3f4b39`.
- Published source-body v6 Safety set: 8/8 current Git blob identities authenticated. The changed `fresh-checks.json` is blob `3c26a1c25f7ff8be27662bf959173c767919ef34`, SHA-256 `ad58ef481fca984528297ba602cc6124ac1822e49aa0a84ba41b4ab777fe5c0c`; its failed manifest expected blob `3f9e9ba7826f20c99f39c3701708f8677a0a3a3a`, SHA-256 `9159a6375ba439f09681f40247b215ff88c40de770f4a0f2ae518269123eba8d`.
- Published RPV-009 v10 Safety set: 7/7 current Git blob identities authenticated. The changed `fresh_checks.json` is blob `f23c2b8d3b830125367e2194d76b9bcc6519aeec`, SHA-256 `35af97b650ba26548778f42a019962c47f346de5d4429960ecae5d52395da0cb`; its failed manifest expected SHA-256 `f9c5ed47ba1918f192531e4f9a29b06c9e50ee9bcfa324e6a8575936a9bd56a6`.
- Immutable source-body v6 target at commit `9eea2b057d906c710465829d46dd1bfd2ee99514`: 13/13 Git identities and 12/12 manifest payloads authenticated; manifest blob `d0082811b799decdc37c0bf645635f8f57aa45b8`.
- Immutable RPV-009 v10 target at commit `54aebd52e38964554e1d9b809316f5e66f17262d`: 17/17 Git identities and 16/16 manifest payloads authenticated; state blob `72525a67f4de1b51b184645fcef51ec4d9bc2e7b`; manifest blob `e908738e90e69db3b08c9348c26fa78c66b97cd7`.

## Independent replay and fresh challenge

- Source-body v6 direct replay: 123/123 twice in disjoint output roots; both receipts byte-identical to each other and the published receipt, SHA-256 `2cc2f7d2c324e488f8af26942225be2187b188eee4c9778c519630d266538f4e`. Independent fresh recomputation returned 12/12 target payloads, 48/48 legacy descriptor identities, 32/32 packet checks, 7/7 parser checks, 4/4 I/O checks, 0 unsafe accepts and 0 false rejects. Decision confirmed `PASS_BOUNDED`, only for synthetic protocol/document/file-integrity scope.
- RPV-009 v10 direct replay: 120/120 twice in disjoint mode-0700 roots; both receipts byte-identical to each other and the published receipt, SHA-256 `3bd8b55fcdb5d31b24e65553b93c93f8f1cdc6baa2a5dc149416f6a41895fcb8`. One initial mode-0755 root attempt fail-closed with `E_IO_ROOT`; it was diagnosed, preserved, and retried once. Independent fresh recomputation returned 8/13 expected, four unsafe accepts, one unhandled portability outcome, zero false rejects, and five blockers. Decision confirmed `REJECT`.

The five controlling v10 blockers remain: Metrology lifecycle after Safety rejection, unrelated revocation identities, outside-descriptor/hardlink provenance, replaceable post-publication pathname identity, and missing typed `O_TMPFILE` capability handling.

## Authority boundary

Source bodies acquired/authenticated remain 0/4 and `UNAVAILABLE_UNVERIFIED`. Operational executions, external calls, deployments, provisioning, credential accesses, permission changes, external messages, physical actions, and gate promotions are all zero. `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; system Safety, Vishnu, and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`; Metrology was not started.
