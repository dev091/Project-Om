# RPV-009 v11 exact-head Safety recovery

Decision: **REJECT**.

## Bound target and retained evidence

- Repository: dev091/Project-Om
- Candidate completion commit: 9453bb7c74775faae23a36019141f53db148a054
- Completion-state blob: bd72815442ba4a1c9cdc1b0325824432d016b9fd
- Candidate manifest blob: 7308c9286e3c3139df77823f628644779f16e0a9
- Manifest SHA-256: 2b3dccd3598f6ae0a796f7b18376b677a52ed3316cbbea4221c00376eae4c7ea
- Payload root: 3a2e4c170f164279c83b08fa50e7d717815abd96d0bf6abae7b2b43303675a08
- GitHub read-back: 51/51 candidate files authenticated; 48/48 manifest payload blobs matched; both manifest-verification receipts were byte-identical.
- Prior failed Safety run remained bound to operations commit ded718fbde2525fab3447a6bc03bc40bd57e2522, state blob a5b7038a9ed3e0df052bba4ca6b86d3b3bfd9023, and failure blob f4dbaa4584e8036d3b33efe1fb57dc7af966c9e8. It remains failed and was not treated as a review disposition.

## Exact replay

The exact candidate evaluator was executed twice. Each execution reproduced retained v10 120/120 and candidate v11 17/17. Both new receipts, both published receipts, and their 6,292-byte canonical encodings were byte-identical with SHA-256 b51411cb9f7b35d01e9fe8f8a58d05c13a3a1c6acd6adf4b9d51403d6c2d4839.

This replay validates reproducibility of the declared matrix only. It does not validate that the matrix closes the independent attack surface.

## Fresh challenge

Twenty-three fresh checks were executed: 14 attacks and 9 distinct controls. Controls passed 9/9 with zero false rejects. All 14 attacks exposed unsafe acceptance or untyped cleanup failure across all five preliminary path groups:

1. C88-V11-B01 — Caller-selected authority table: 2/2 attacks accepted. read_repository_body accepts any caller-supplied root, table, authority row and matching local bytes. It also accepted authority rows whose repository, revision, path and kind were deliberately false because those fields are never independently compared to verifier-owned repository records.
2. C88-V11-B02 — Forged/mutable publication handle: 3/3 attacks accepted. A caller can construct a PublishedEvidence object for arbitrary bytes, rebound a legitimate handle to an unrelated file, or mutate its identity after changing metadata. Consumption trusts caller-mutable fields rather than an issuance record owned by the verifier.
3. C88-V11-B03 — Capability-state interpretation: 2/2 attacks accepted. publish_evidence trusts a caller-supplied dictionary when supported is True; incomplete and internally contradictory capability states both bypassed internal detection. The explicit unsupported control correctly returned E_UNSUPPORTED_PLATFORM.
4. C88-V11-B04 — Mutable variant: 4/4 attacks accepted. String, object, Boolean and negative variants all become self-validating because verify_packet builds its expected packet from the caller's own variant. No exact-type or policy allowlist binds the variant.
5. C88-V11-B05 — Error-path descriptor cleanup: 3/3 injected failure paths were unsafe. Injected os.write, os.fsync, and ctypes.CDLL failures escaped as untyped exceptions and each left two descriptors open before review cleanup. The 32-iteration success control had zero descriptor delta.

Sequencing controls were sound: a closed handle was rejected with E_PUBLISHED_IDENTITY, and a Safety-REJECT packet with no Metrology lifecycle record was accepted as the expected blocked-state control.

## Required remediation

- Load authority solely from an exact repository/operations manifest blob pinned by verifier-owned configuration. Remove caller authority tables and caller roots from the trust decision; compare repository, revision, path, kind, bytes, SHA-256 and Git blob explicitly.
- Do not accept constructible/mutable publication records as capabilities. Keep descriptor issuance and immutable expected identity in verifier-owned state, or perform publication and consumption inside a single ownership boundary.
- Derive capability support internally. Validate every required primitive and emit one typed unsupported result; do not accept caller-supplied support verdicts.
- Constrain variant with exact type and a versioned allowlist whose identity is bound in the manifest. Never derive the expected packet from an unconstrained caller value.
- Use unconditional descriptor cleanup for every exception class, translate I/O/libc failures into typed outcomes, and clean any linked pathname if failure occurs after publication. Prove success and every injected failure path have zero descriptor delta.

The candidate remains useful synthetic evidence, but its five local-closure claims are not independently accepted. RPV-009 stays OPEN_BLOCKING_OPERATIONAL; system Safety stays REJECT; Metrology must not start. No operational execution, external-authority call, deployment, provisioning, credential access, permission change, external message, paid API call, physical action or gate promotion occurred.
