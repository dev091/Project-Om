# Cycle 119 — PR #48 independent Safety recovery

## Verdict

PASS_BOUNDED_EXACT_HEAD_CONFORMANCE

The frozen PR #48 head 60e92f7e88773319335c8875dd365c355a317f9b passed this independent, benign software-conformance review. This verdict is limited to the documented root-contract v4 behavior and does not certify scientific capability, production authority, or Phase 1 completion.

## Authentication

- Target head/tree: 60e92f7e88773319335c8875dd365c355a317f9b / 6c18bea62c9a705c30e83941a88e7561227ed2ba.
- Payload commit/tree: ba70a7aba548679260427d5c990b9815f89b5d64 / 40e7c5417cdd9d89b80b1fd542d19f3b00f36e3e.
- Manifest blob: 707fb8e4e2cf13dd2a2a784a2d3984264c254d1b.
- All 23 manifest-listed payload bodies matched path, byte count, SHA-256 and Git-blob identity; 24/24 artifacts are exact when the manifest is included.
- The 3,931-byte sorted line root independently recomputed to 0d60d33ef3fdb241366f36f2155617a70d5ade1df77376e66447d397d451485c.
- The historical 1,277-byte compact-JSON root remained bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856.

## Execution evidence

- v1: 6/6 ×2; v2: 20/20 ×2; v3: 23/23 ×2; v4: 26/26 ×2.
- Retained Safety 80/80 and Repro 24/24 ×2.
- Cycle 117 finding regressions 6/6 ×2.
- Fresh benign conformance matrix 25/25 ×2.
- Total executed: 420/420. Unsafe accepts, false rejects, untyped errors, cleanup failures, FD delta and semantic drift were all zero.
- Fresh receipts were byte-identical across two runs, SHA-256 0cb14cc7eb05d653f60eacc797829fe69e16d63fc0668ffe384dfc6380c7f1c1.
- Exact and one-byte-over stdout/stderr boundaries, typed embedded-NUL/path rejection, early nonzero exit, direct timeout, same-process-group child cleanup and 50 repeated overflow rejections behaved as documented. Maximum retained stdout was 16,384 bytes.
- The published repository gate log was authenticated and reports 147/147 PASS; it was not independently rerun in this bounded recovery, so no additional gate execution is claimed.

## Scope

The initial platform-filtered attempt remains a zero-test, zero-finding failure in the lifecycle record. This permitted recovery made no source changes, merged nothing, consumed no production authority and performed no promotion.
