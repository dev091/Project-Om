# Cycle 115 independent PR #44 root-contract v2 reproducibility review

## Verdict

`REJECT_EXACT_ROOTS_REPRODUCED_BUT_TYPED_PARSER_BOUNDARY_INCOMPLETE`

The frozen PR #44 head/tree `a3c336e2ec2e697d328631f193c582790eecfa49` /
`eea3879fa649a80874ac92fe9fe2aacab816ed8a` was authenticated independently.
All seven payload blobs and the manifest blob were read back exactly from GitHub;
the byte-exact bound Cycle 110 manifest was also resolved at its declared evidence
head/path/blob.

## Reproduction

- Independent code, not the candidate root function, recomputed the historical
  **5/5** payload root twice: 1,277-byte canonical preimage and SHA-256
  `bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`.
- Independent line-framing code recomputed the PR #44 package **7/7** root twice:
  1,255-byte preimage and SHA-256
  `1c9b4f3af5590648334e6784d22c8110a81e16368eea3bef89c658ef90131fc0`.
- Shuffled input/storage order produced zero drift. Removing LF, using CRLF,
  adding a domain prefix/BOM or trailing space produced five distinct roots.
- Supplied v1 tests: **6/6 x2 PASS**; supplied v2 tests: **20/20 x2 PASS**;
  exact CLI receipts were byte-identical; full repository gate: **147/147 PASS**.

## Fresh challenge

The 24-case matrix was executed twice across timezone/hash-seed variants with zero
semantic drift. Per run it produced **16 typed rejects, 5 contract-contradicting
accepts and 2 untyped errors** (7 contract failures):

1. `C115-REP-001` (**HIGH**): a 5,000-digit JSON integer escapes as raw
   `ValueError`; a 10,000-deep array escapes as raw `RecursionError`. The declared
   stable typed malformed-input boundary is incomplete and parsing is not bounded.
2. `C115-REP-002` (**HIGH**): `parse_json_document` accepts escaped lone-surrogate
   keys and values, contradicting the v2 parser contract's invalid-Unicode reject.
3. `C115-REP-003` (**MEDIUM**): public path canonicalization accepts crafted `str`
   subclasses that bypass absolute, C0 and DEL checks because it uses `isinstance`
   instead of exact built-in type checks.

The exact known manifest remains byte-bound and its roots are genuinely
reproducible; these findings do not prove a forged bound manifest is accepted.
They do falsify the broader claimed parser/public-boundary closure. No production,
scientific, source-body, institutional, Phase 1 or promotion gate was advanced.

## Required remediation

Bound JSON size/depth/integer parsing before semantic work; translate parser-limit
failures to `PayloadRootError`; recursively reject non-Unicode-scalar strings; and
enforce exact built-in types at all public object boundaries. Then replay the same
frozen matrix under independent Safety and Reproducibility review.
