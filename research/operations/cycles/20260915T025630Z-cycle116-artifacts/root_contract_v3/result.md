# Cycle 116 root-contract v3 candidate

## Verdict

`PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEW`

The rejected PR #44 root-contract v2 was remediated without changing workbench
scientific semantics or the historical payload-root algorithm. The five-payload
preimage remains 1,277 bytes and its SHA-256 remains
`bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`.

## Remediation

- JSON is rejected before recursive decoding when raw bytes, nesting, token count,
  container width, string length or integer digits exceed explicit limits.
- Non-finite numbers, duplicate keys, malformed UTF-8, lone surrogates and every
  parser/limit failure produce `PayloadRootError`.
- Public arrays, objects, strings, paths, identifiers and integer fields require
  exact built-in runtime types.
- Repository paths enforce NFC POSIX form and reject traversal, aliases, C0/C1/DEL,
  bidi controls, Windows drive/reserved aliases, colon and trailing dot/space.
- The mutable filesystem manifest loader now always fails closed. The authority
  loader reads only the pinned `commit:path` Git blob with replacement refs disabled,
  a scrubbed Git environment and commit/path/blob/SHA-256/size verification.

## Execution evidence

- Historical v1: 6/6 x2 PASS; v2: 20/20 x2 PASS.
- Candidate v3: 23/23 x2 PASS.
- Published Cycle 115 Safety matrix: 80/80 x2 PASS.
- Published Cycle 115 Repro matrix: 24/24 x2 PASS.
- Unchanged repository gate: 147/147 PASS.
- Aggregate: 453 executions; unsafe accepts, false rejects, untyped errors, FD
  delta and semantic drift were all zero.
- The two holdout receipts are byte-identical, SHA-256
  `90e83f5f301975c20122ae2eb7e396d93ec318ab120f9b5c28975127ff0deb36`.

An initial repository-gate attempt against an incomplete copied snapshot produced
17 missing-environment/file errors. It was diagnosed and retained in `commands.log`;
it was not used as acceptance evidence. The exact complete checkout then passed.

## Limits and next gate

This is a bounded candidate, not independent acceptance. It does not authenticate
missing scientific source bodies, consume production authority, promote a champion,
or clear Safety, Metrology, Vishnu, Mahesh, freeze or Phase 1 gates. Fresh independent
Safety and Reproducibility review must target the immutable published head.
