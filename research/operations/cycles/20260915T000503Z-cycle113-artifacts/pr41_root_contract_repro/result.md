# Cycle 113 independent PR #41 root-contract reproducibility review

## Verdict

`REJECT_EXACT_ROOT_REPRODUCED_BUT_PARSER_AND_SELECTION_CONTRACT_UNBOUND`

The historical numerical claim is reproducible: all five original payload identities authenticate, the independently implemented compact-JSON construction produces exactly 1,277 bytes, and SHA-256 is exactly `bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`. The Cycle 112 package also authenticates 7/7 payloads and independently reproduces package root `51639a507a10d147b7d55d9a8a95dc9474192026fc1215fd552ccacd18dff31b` from a 1,227-byte path-NUL-sha256-NUL-size-LF preimage.

The broader bounded contract cannot pass independent review because fresh ambiguity tests identified three unresolved findings. Default JSON parsing accepts duplicate keys with last-key-wins behavior (`C113-REP-001`, HIGH). The executable utility does not enforce its declared immutable bound manifest or eligible payload set, accepts unknown root keys, self-inclusion, and an arbitrary extra payload with a caller-updated claimed root (`C113-REP-002`, HIGH). A lone-surrogate path raises raw `UnicodeEncodeError` rather than the promised typed error (`C113-REP-003`, MEDIUM).

## Exact target and evidence

- Repository: `dev091/Project-Om`
- Frozen PR #41 head: `fa03b4d4492d91a3536e1efdfe7813b15781a8fb`
- Frozen tree: `1208987a435763fbaea11ee53e79d410a1872f8f`
- Payload parent: `155600e2c476e1b501a04788a40f2e27b1852c80`
- Stacked PR #38 head: `fbb2e4119f2efa069f09b877cea67347dc172697`
- Original manifest blob: `76c54a7b844e1e1d6fe3f8b7527cd5bf8621e988`
- Cycle 112 package manifest blob: `fc8f982ed0fe4ee4dcb3667dc6ba3fdebe0b8f09`
- Reviewer runtime: `/root/cycle113_pr41_repro`

## Execution evidence

- Independent payload and root replay: 5/5 original and 7/7 package payloads exact, run twice without drift.
- Supplied suite: 6/6 twice (12 executions), zero drift.
- Fresh ambiguity suite: 14/14 observations twice; four contract-contradicting accepts and one untyped error reproduced per run, zero drift.
- Compile: PASS.
- Unchanged repository gate: 147/147 PASS. A benign `StarletteDeprecationWarning` was retained.

## Scope and next remediation

This review does not change workbench behavior or certify authority, source bodies, institutional capability, champion promotion, scientific capability or production use. Remediation must use duplicate-key-rejecting JSON parsing, bind exact repository/head/path/blob/body identity or an immutable expected identity at the executable boundary, enforce the exact eligible payload set and manifest exclusion, and type UTF-8 path failures. A separately versioned candidate then requires fresh independent replay.
