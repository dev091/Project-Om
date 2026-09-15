# Cycle 117 independent PR #46 reproducibility review

Verdict: **REJECT_BOUNDED_REPRODUCIBILITY_CONTRACT**

This review targeted only frozen PR #46 head
`27abfeff7af256c45e72dec8f6d1e432662186ff` and tree
`e6d2693a429a4995cc00230a9371784e9c3f3000`. The exact target, payload commit/tree,
manifest blob, ten payload identities, package root, and historical root authenticated.

## Reproduced evidence

- Package root: `498a74709db33d578a8b69867107d4d10974c18a818fd3e0221f554bd8eed90b`.
- Historical preimage/root: 1,277 bytes /
  `bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`.
- The declared 453-execution aggregate reproduced: v1 6 x2, v2 20 x2, v3 23 x2,
  retained Safety 80 x2, retained Repro 24 x2, and the exact repository gate 147 x1.
- The repository gate also passed a second environment run, 147/147.
- Matrix receipts were byte-identical across two Python builds, multiple
  `PYTHONHASHSEED`, `TZ`, `LC_ALL`, and separate checkout paths:
  `90e83f5f301975c20122ae2eb7e396d93ec318ab120f9b5c28975127ff0deb36`.

## Blocking findings

1. **C117-REP-001 (HIGH): untyped repository-path rejection.**
   An exact built-in string containing an embedded NUL reaches `os.lstat` and raises
   plain `ValueError`, not the contract's stable `PayloadRootError`. This reproduced
   in all three fresh runs.
2. **C117-REP-002 (HIGH): Git output limit is post-materialization.**
   `subprocess.run(..., stdout=PIPE)` captures the complete Git blob before checking
   its size. A 2,097,152-byte pinned blob was fully materialized before rejection,
   128 times the documented 16,384-byte document bound. A timeout is not an output or
   memory bound.

Host-only runtime fields (Python version, absolute interpreter path, timezone, locale,
and hash seed) are retained separately and are not treated as canonical evidence.
No workbench scientific semantics, production authority, promotion, or Phase 1 gate
was changed. A separately versioned recovery needs total typed repository-path handling
and streaming/bounded Git-object acquisition, then fresh exact-head Safety and
Reproducibility review.
