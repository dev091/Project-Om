# Cycle135 PR #64 independent Safety review

Verdict: `REJECT_FAIL_OPEN_MANIFEST_VERIFIER`.

## Exact target and positive evidence

PR #64 was open, draft, and unmerged at review. Frozen head/tree: `15fbaf8551b5fadcff86d41186d788e69e26066a` / `65e8c40466cd7baa83c9329de8c10932d6836adc`. Its payload commit/tree are `25ab185a367f7fd09ff5b959071239bf71f16f45` / `1aedfb2477b349a9afeb9af6ac8eee5b354d1275`, directly descended in two commits from frozen rejected PR #63 head `67ceb3a4ff378f48a47e713f5692b12e3fdb3a68`.

The published manifest is valid JSON, its directory readback matches all 12 declared Git blob IDs and byte sizes, and its declared canonical real-LF preimage independently reproduces to 3,178 bytes with root `ffd493997d89f8af983824a389ff54e641e31867b495ef610c7d6c145cd5f52c`. The supplied publication suite was freshly reconstructed from exact fetched blobs and passed 8/8 twice (16/16). This does not relabel inherited Cycle134 988/988 evidence as fresh execution.

The three prior publication attacks were replayed twice and typed-rejected each run: literal `\\n` suffix (`MANIFEST_JSON`), wrong blob identity (`MANIFEST_BLOB_0`), and wrong root (`MANIFEST_ROOT_SHA256`).

## Blocking fresh findings

Expanded benign malformed/schema/type/order/path/lineage probes were executed twice with identical results: 23 fresh challenges per run, 21 unsafe accepts and 2 untyped errors.

- Framing is not exact: missing terminal LF, extra LF, leading whitespace, and trailing whitespace all pass.
- Canonical set semantics are absent: unsorted records, duplicate paths, and omission of repository-tree payloads pass.
- Repository authority remains caller-supplied: a fabricated `exact_tree` with matching fake blob IDs passes; the verifier performs zero repository reads and does not bind `payload_tree` or `payload_commit`.
- Consequential lineage/policy fields are unvalidated: substituted PR63 parent, root algorithm, publication-last flag, and Phase1 state pass.
- Closed typing/schema is absent: extra top-level fields, duplicate JSON keys, boolean count/byte values, and non-standard NaN pass.
- Unsafe paths pass when supplied by the caller mapping: traversal, absolute, and Unicode-format-control paths.
- Malformed tree authority produces untyped `TypeError` (non-mapping) and `ValueError` (bad pair shape).

There were no premature repository callbacks because this verifier performs no repository operation at all; that is itself the authority gap. Local positive bytes plus a caller-supplied mapping cannot authenticate a frozen repository tree.

## Required recovery

Use a repository-backed loader pinned to the declared commit/tree; reject all non-canonical raw framing and duplicate JSON keys; require an exact closed top-level schema and exact primitive types; require sorted unique safe paths and exact equality between declared payload paths and the repository-derived set; bind repository, commit, tree, parent lineage, root algorithm and gate fields; translate every malformed input to typed `ManifestError` before any repository operation. Re-run these preserved probes twice and then obtain fresh independent Safety and Metrology reviews.

PR #63 remains rejected. Phase 1 remains `IN_PROGRESS`; authenticated external bodies `0/4`; promotions `0`; no merge or certification.
