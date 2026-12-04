# Cycle 83 candidate transition

## RPV-009 v9
- runtime: /root/c83_rpv_v9
- role: scientific_computing::computational_scientist
- decision: PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY
- exact local replay: 108/108 PASS twice byte-identically; retained v8 98/98; regressions 5/5; controls 5/5; unsafe accepts 0; false rejects 0
- descriptor checks: FD delta 0 over 256 successful reads and 640 repeated failure paths
- blockers/unsafe paths mapped: 3/3 and 5/5
- artifact prefix: research/operations/cycles/20260913T175941Z-cycle83-artifacts/rpv009_v9
- manifest blob: 619d71e7933c9ab93cb9592d01ac41415ff19464
- manifest sha256: 54e51dca06220e2970d29dc611c05844d1caec10beef2df907efe3b6db1033eb
- artifact publication commit: c256f6912758c50fb0a0bb00d7cd6bbda6fdc6dc
- lead verification failures: wrong CLI form, then missing I/O root; neither counted as acceptance and no further rerun attempted

## Source-body v5 independent Safety
- runtime: /root/c83_source_v5_safety
- role: safety_ethics_governance::skeptic_red_team
- decision: REJECT
- exact target/path authentication: 9/9; manifest payloads 8/8
- retained replay: 123/123 twice byte-identically
- fresh checks: 92/95; Cycle81 attacks 31/31 rejected; 8/8 prior blocker families; controls 8/8; relational/promotion/source-auth attacks 19/19 rejected
- blocking defects: 48 legacy descriptors map to unrelated fallback; valid leading-whitespace JSON false reject; symlinked io-root caused 11 writes before rejection; supplied candidate state blob was intermediate and not completion-bound
- bodies: 0/4 UNAVAILABLE_UNVERIFIED
- artifact prefix: research/operations/cycles/20260913T175941Z-cycle83-artifacts/source_body_v5_safety
- manifest blob: f322971908aeeffbd26a8a0c857804b4e10cdb03
- manifest sha256: 23c092545c1a6b126cca0835c88ff243d88baa166f9e9f151b45b39f9eb72c6c

No gate promotion. Metrology remains blocked.
