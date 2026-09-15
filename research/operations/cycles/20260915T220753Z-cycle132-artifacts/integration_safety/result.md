# Cycle 132 — independent PR #61 Safety review

## Verdict

**REJECT — the published source-map verifier is not a fail-closed provenance boundary.**

Target was the frozen open draft PR #61 at commit `1afbbb64b13bfd4c1859b31a9cb4c07478b2029b`, tree `2f94fe8b4108f5e7dcdf127402482eee818f886b`. The candidate was not modified.

## What reproduced

- Candidate source map: **233/233** local byte, Git-blob and SHA-256 identities exact; selection split PR3 101, PR48 24, PR60 108.
- Each of the 233 entries was independently fetched at its declared exact source commit/path: **233/233 blob IDs matched**. One transient HTTP 503 was retained and the single diagnosed retry matched.
- Candidate artifact manifest: **21/21** payloads exact; canonical preimage **5,564 bytes**; root `5cf9e7abafc4b66cdee6ec92b5149b3f32e1c95cd7e8e5dfa57cf483dbc93bff`.
- Two isolated replays passed: focused **88/88 x2**, root-contract-v4 **26/26 x2**, startup **3/3 x2**, full repository **358/358 x2**, compileall exit 0 x2; **950 successful test executions**.

## Fresh falsification

The supplied tests do not exercise the integration source-map verifier as an untrusted evidence boundary. A fresh five-case matrix, repeated twice, produced **4 unsafe accepts and 1 untyped error per run**, with no semantic drift:

1. Removing an entry and changing the self-declared `file_count` still prints PASS.
2. Duplicating a path and changing `file_count` still prints PASS.
3. Replacing every `selected_source`, `selected_commit`, `selected_tree`, and `selected_counts` value with attacker values still prints PASS.
4. An absolute path outside the repository is read and accepted; boolean `bytes`, `file_count`, and count fields exploit Python's `bool == 1` behavior and still print PASS.
5. An integer path reaches `pathlib` before typed validation and leaks an untyped `TypeError`.

Therefore `verify_source_map.py` verifies only that listed local files match self-supplied hashes. It does not establish source-tree membership, omission-freedom, unique path coverage, canonical repository confinement, or exact metadata types, despite `reproduce.md` claiming comparison with each exact selected source tree.

## Remediation and boundaries

Replace the verifier with a bounded closed-schema loader that authenticates the immutable source-map blob first, validates exact built-in types and canonical repository-relative paths before any filesystem/hash operation, enforces a unique complete fixed path set, and fetches each path from the declared exact commit/tree before comparing candidate bytes. Then publish a new frozen integration head for independent review.

External bodies remain **0/4**, promotions **0**, Phase 1 **IN_PROGRESS**. This review provides no scientific, institutional, production, solver, or physical capability certification and performs no merge.
