# Project Om Cycle 87 — independent Metrology replay of source-body v6

## Assignment and boundary

- Task: `phase1-brahma-water-source-body-recovery-protocol-6-review/metrology_verification::reproducibility_reviewer`
- Team/role: `metrology_verification::reproducibility_reviewer`
- Exact completion target: commit `d864512cfd9e6d37e56d409528581f3fba8a6b15`, state blob `b6d8a6622cdebb491bd39487233db098ec1d86c4`
- Corrected Safety recovery manifest: blob `8ac39caaa2673a931b3a2076523987eda818daf2`, SHA-256 `85737d5e222b3c41365a641d08936f802e696224c19674124b557528378b0ace`
- Source-body v6 target: commit `9eea2b057d906c710465829d46dd1bfd2ee99514`, manifest blob `d0082811b799decdc37c0bf645635f8f57aa45b8`
- Scope: read-only exact GitHub targets and bounded local digital replay. No external acquisition, source authentication, deployment, provisioning, credentials, permissions, messaging, physical action, or gate promotion.

## Independent method

1. Resolved the exact completion commit and state blob through the GitHub connector.
2. Resolved every Git blob named by the corrected recovery publication and source-v6 manifest. This covered 19/19 recovery-publication identities and 13/13 source-v6 identities.
3. Recomputed SHA-256, Git-blob identity, byte count, confinement, regular-file and non-symlink checks locally. The recovery manifest's 16 payloads were verified twice without mutation; its two already-published verification receipts were separately resolved and retained.
4. Executed source-v6's exact evaluator twice in disjoint empty I/O roots. Both runs returned 123/123 with zero failures and produced bytes identical to each other and the published receipt.
5. Re-executed the Safety verifier as an executable protocol but made an independent Metrology disposition from its case-level output. Counts were enforced directly: fresh 32/32, descriptor identities 48/48, parser 7/7, I/O 4/4, zero unsafe accepts and zero false rejects.
6. Preserved the Cycle86 lead publication-integrity rejection and both Cycle85 platform-filtered Safety failures. None was relabeled successful.

## Evidence reproduced

- Completion commit/state: authenticated by exact identifier.
- Corrected recovery publication: 19/19 identities.
- Recovery manifest: 16/16 payloads, twice, stable manifest and payload root.
- Source-v6: 13/13 paths and 12/12 manifest payloads.
- Replay: 123/123 twice; 57,558 bytes each; SHA-256 `2cc2f7d2c324e488f8af26942225be2187b188eee4c9778c519630d266538f4e`; byte-identical to the published replay.
- Fresh challenge: 32/32; 26 invalid cases rejected and six controls accepted; unsafe accepts 0; false rejects 0.
- Descriptor identities: 48/48.
- Parser checks: 7/7.
- I/O checks: 4/4, including zero-write symlink attacks and read-only hardlink control.
- Source bodies acquired/authenticated: 0/4; all remain `UNAVAILABLE_UNVERIFIED`.

## Disposition

`PASS_BOUNDED_REPRODUCIBILITY`

This disposition applies only to immutable publication integrity and repeatability of the synthetic source-body v6 protocol. It does not authenticate any external body, establish operational evidence, certify scientific capability, close RPV-009, or promote any Phase 1 gate.

