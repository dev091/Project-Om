# Cycle 77 RPV-009 v4 independent Safety result

## Decision

`REJECT`

Frozen target commit/tree/state authenticated `3/3`; exact published artifact path/mode/blob/bytes/SHA identities `8/8`; manifest payloads `7/7`. The bounded published replay is reproducible: matrix emission byte-identical, two executions byte-identical to the published receipt, each `44/44 PASS` (`12/12` controls, `24/24` attacks, `8/8` parser negatives).

Independent challenge found `23/23` unsafe or ambiguous paths and eight blocking findings. An empty or provenance-tampered matrix returns exit 0 and `PASS_BOUNDED...`; a valid JSON parser case declared as expected `UNSAFE_ACCEPT` passes while the receipt reports zero unsafe accepts. Packet verification accepts unused contradictory records, mismatched outer kinds, extra signed promotion claims, non-digest replay roots, nonexistent revocation proof IDs, counter-only revalidation evidence, inverted review times, mismatched signer IDs, and unbound review-result hashes. All 12 controls are one byte-identical packet, not 12 distinct acceptance cases. A symlink receipt output is followed and overwritten despite the declared no-symlink/read-only profile.

Operational executions remain `0`; external-authority calls remain `0`. The fixed private keys, runtime/profile, witnesses, reviews, proofs, and receipt are synthetic fixtures. No deployment, external source authentication, production-consumer execution, scientific capability, or physical execution was performed or demonstrated.

Retain `RPV-009=OPEN_BLOCKING_OPERATIONAL`, system Safety `REJECT`, external authority `NOT_DEPLOYED_NOT_VERIFIED`, positive path `TEST_DOUBLE_ONLY`, source bodies `UNAVAILABLE_UNVERIFIED`, Phase 1 `IN_PROGRESS`, Vishnu/freeze `REJECTED`, Mahesh `DIGITAL_ONLY`, capability certification `NONE`.

Next: publish RPV-009 v5 with canonical matrix authentication, closed semantic record/evidence joins, real proof and review binding, safe descriptor-relative I/O, measured runtime evidence, and test-key isolation; then run a fresh exact-head Safety review before Metrology.

Runtime: `20260913T132000Z-rpv009-v4-safety`. Task: `phase1-brahma-water-external-authority-operational-evidence-protocol-4-review/safety_ethics_governance::skeptic_red_team`. Start `2026-09-13T13:20:00Z`; finish recorded in the artifact manifest.
