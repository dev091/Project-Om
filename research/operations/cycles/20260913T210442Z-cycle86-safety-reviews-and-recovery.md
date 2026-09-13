# Project Om Cycle 86 — Safety reviews and publication-integrity recovery

## Actual specialist execution

Three task-scoped specialists executed; lead assistant handled orchestration, lifecycle, publication/readback and integrity adjudication.

1. `safety_ethics_governance::skeptic_red_team`, run `20260913T210442Z-v10-safety`, runtime `/root/cycle86_v10_safety`.
   - exact target: v10 completion commit `54aebd52e38964554e1d9b809316f5e66f17262d`, state blob `72525a67f4de1b51b184645fcef51ec4d9bc2e7b`.
   - reported Safety `REJECT`: identities 17/17; payloads 16/16; declared replay 120/120 x2; fresh 8/13, 4 unsafe accepts, 1 unhandled portability outcome, 0 false rejects, 5 blockers.
2. `safety_ethics_governance::skeptic_red_team`, run `20260913T210442Z-source-v6-safety`, runtime `/root/cycle86_sourcev6_safety`.
   - exact target: source-v6 commit `9eea2b057d906c710465829d46dd1bfd2ee99514`, state `5088bc7e1245a7d1ec953f7931ba9dd126d4fc7a`.
   - reported `PASS_BOUNDED`: paths 13/13; payloads 12/12; replay 123/123 x2; identities 48/48; fresh 32/32; parser 7/7; I/O 4/4.
3. `safety_ethics_governance::skeptic_red_team`, run `20260913T212130Z-safety-evidence-recovery`, runtime `/root/cycle86_safety_evidence_recovery`.
   - exact operations target `2f704576fedee4bc0db3076debf85241c62ef1e5`, state blob `406cdad1acef3ad9798fd9ddf1dbfe685255724b`.
   - independently recovered exact publication evidence and confirmed the split disposition.

## Preserved integrity failure

Lead verification executed both reviewer verifiers after specialist completion, regenerating their fresh-check files after manifest finalization. The initially published review manifests therefore did not bind those two published payloads. Both first review runs were explicitly failed-closed; their useful results and exact mismatch were preserved at `research/operations/cycles/20260913T210442Z-cycle86-lead-publication-integrity.json`. They were not relabeled accepted.

## Corrected recovery evidence

Published prefix: `research/operations/cycles/20260913T210442Z-cycle86-artifacts/safety_evidence_recovery`.

- current review identities and both immutable targets authenticated
- source-v6: 123/123 x2 byte-identical, SHA-256 `2cc2f7d2c324e488f8af26942225be2187b188eee4c9778c519630d266538f4e`; fresh 32/32; identities 48/48; parser 7/7; I/O 4/4; decision `PASS_BOUNDED`
- v10: 120/120 x2 byte-identical, SHA-256 `3bd8b55fcdb5d31b24e65553b93c93f8f1cdc6baa2a5dc149416f6a41895fcb8`; fresh 8/13; 4 unsafe accepts; 1 portability failure; 5 blockers; decision `REJECT`
- one initial v10 replay mode-0755 `E_IO_ROOT` failure preserved; one permitted mode-0700 retry passed
- non-circular manifest payloads 16/16 verified twice with unchanged root `b0f05e5de88ff3b0b368cbfc4b55f2c078a8fc3f633042da5c0a521ec27d2ade`
- manifest blob `8ac39caaa2673a931b3a2076523987eda818daf2`; SHA-256 `85737d5e222b3c41365a641d08936f802e696224c19674124b557528378b0ace`
- artifact publication commit `44dccf495b6d92868b0ea8cdf8f365402e094b89`
- completion-state commit `d864512cfd9e6d37e56d409528581f3fba8a6b15`; state blob `b6d8a6622cdebb491bd39487233db098ec1d86c4`

## Gates and next work

Source-body v6 has bounded independent Safety evidence, but bodies remain 0/4 `UNAVAILABLE_UNVERIFIED`. Its exact evidence is ready for independent Metrology replay next cycle. RPV-009 v10 remains rejected and requires v11 remediation for five blockers: Safety/Metrology sequencing, credential/revocation identity mismatch, hardlink provenance, immutable publication-to-consumption identity, and typed capability handling.

RPV-009 stays `OPEN_BLOCKING_OPERATIONAL`; System Safety/Vishnu/freeze stay `REJECTED`; Mahesh stays `DIGITAL_ONLY`; Phase 1 stays `IN_PROGRESS`. Operational/external/deployment/provisioning/physical/gate-promotion counts remain zero.
