# Cycle 104 — Independent Safety Review of Path-Policy Supersession

**Role:** `safety_ethics_governance::skeptic_red_team`  
**Task:** `phase1-authority-join-path-policy-supersession-safety-1`  
**Verdict:** `RECOMMEND_PORTABLE_AUTHORITY_PATH_V2_POLICY_ONLY_NO_CANDIDATE_ACCEPTANCE`

This is a read-only policy recommendation. It is not a v7 candidate, candidate Safety acceptance, Metrology evidence, source-body authentication, or gate promotion.

## Exact target and replay

- Source operations head: `616920792834b02cb206bc900135c634441c605a`.
- State blob `16ae243eb44e3a3e5088dc52a157ef06dd0d2a09` was retrieved from the repository; it records revision 256, 197 completed, 84 failed, 13 queued, and the Cycle 103 failed task.
- Frozen failed-evidence head: `6bcfbe4ca36724d98a14e8c6ec750435d2339b94`.
- Manifest blob/SHA-256: `86e57ddb5a33974f1e39c434cc6d3666af4904ec` / `1a1308072a8c70c602022acdb5ac3a9a160db994361349ea23894098ebd8616f`.
- All 25 payloads were checked for exact byte count, SHA-256, and Git blob; 25/25 matched. Recomputed payload root matched `14406f8bf291914be432d8388b0c2397d5a644ccbcc120b5e8dc637c38ef491c`.
- Fresh replay: 482/486 matches—220/220, 92/92, 65/67, 29/31, 52/52, 24/24. Unsafe accepts / false rejects / untyped errors / FD delta: 0 / 4 / 0 / 0.
- Current-host probe created names containing `:`, U+0085, and U+202E and preserved exact UTF-8 bytes. This demonstrates POSIX-like permissiveness, not cross-platform safety. No native Windows/macOS test ran.

## Decision: portable authority path v2

Adopt a separately versioned `project-om.portable-authority-path.v2` policy for paths selecting repository/operations authority objects. It is intentionally narrower than a POSIX filesystem or Git tree.

1. Require a Unicode-scalar JSON string bound and compared as exact UTF-8 bytes. It must be non-empty and repository-relative, use `/` only, and have no leading/trailing slash, empty/`.`/`..` component, backslash, or NUL. No case-folding or normalization fallback.
2. Reject `:` in every component, including `dir:part` and `1:`. Microsoft reserves colon in ordinary names, uses it for drive syntax, and uses `filename:stream` for NTFS streams; a drive-letter-only filter is insufficient.
3. Reject Windows-reserved `<`, `>`, `"`, `|`, `?`, `*`, backslash, trailing dot/space, and device basenames case-insensitively, including documented superscript-digit forms. Never canonicalize unsafe into safe.
4. Reject C0, DEL, all C1 controls (including U+0085 NEL), U+2028/U+2029, and every pinned `Bidi_Control=Yes` code point, including U+202E RLO. NEL causes a mandatory line break; RLO changes visual ordering.
5. Retain separator-confusable rejection and pin the Unicode property-data version so a runtime library upgrade cannot silently alter the accepted set.
6. Bound components to 128 UTF-8 bytes and the full path to 240 UTF-8 bytes, subject to full authority-record inventory before activation. The two current records are 31 and 100 bytes. Never truncate an over-limit path.
7. Resolve exact immutable Git commit/tree/blob and compare returned path bytes. Checkouts, local existence, caller normalization, and caller `authenticated` flags remain non-authoritative.

Stable typed codes: `AUTH_PATH_TYPE`, `AUTH_PATH_NOT_RELATIVE`, `AUTH_PATH_COMPONENT`, `AUTH_PATH_LENGTH`, `AUTH_PATH_WINDOWS_RESERVED_CHAR`, `AUTH_PATH_COLON_RESERVED`, `AUTH_PATH_WINDOWS_DEVICE`, `AUTH_PATH_TRAILING_DOT_SPACE`, `AUTH_PATH_CONTROL`, `AUTH_PATH_BIDI_CONTROL`, `AUTH_PATH_SEPARATOR_CONFUSABLE`, `AUTH_PATH_INVALID_SCALAR`. Machine code must be separate from prose.

## Supersession without rewriting history

Preserve immutable harness blobs fresh67 `daf968ff8d725c94827ee531412b91887c48fb6b` and fresh31 `0aa5601ac7642006c45158361e37cf0c063d237e`. Publish three new records on a separate feature branch:

1. `portable-authority-path-policy.v2.json`: policy ID, integer epoch 2, pinned Unicode data version, limits, rules, predecessor policy blob.
2. `path-policy-supersession.v2.json`: one exact row per `C103-MATRIX-POLICY-001..004` with old blob/case/`PASS`, new rule/`REJECT`/typed code, rationale, review evidence, replacement case.
3. `path-policy-matrix.v2.json`: four negatives plus paired valid controls—`dir-part/...`, `1/...`, and ordinary Unicode controls.

Old files, IDs, expectations, outputs, verdicts, and Cycle 103 failure remain byte-identical. A v2 aggregate must execute them and separately report `historical_original_expectation_match` (four mismatches remain) and `authorized_policy_deltas` (exactly 4/4). It may say `PASS_UNDER_POLICY_V2_WITH_4_DECLARED_HISTORICAL_DELTAS`; it must not say the old 486-case matrix passed. Any fifth mismatch, missing old case, changed old blob, wrong typed error, or unexpected acceptance fails.

Bind the exact v2 policy blob and SHA-256—not merely `v2`—in the authority index, candidate, receipt, and operations minimum-epoch record. Set monotonic `minimum_authority_path_policy_epoch: 2` only after review. Missing, boolean, string, duplicate, lower, unknown-higher, or unpinned versions fail closed. No `latest`, fallback, or caller-selected version. A v1 reader may replay history but cannot authenticate/promote v2. Rollback requires a new reviewed supersession; branch movement cannot lower the epoch.

## Evidence, uncertainty, and dissent

Authoritative sources accessed 2026-09-14:

- Microsoft naming rules: https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file
- Microsoft NTFS stream naming: https://learn.microsoft.com/en-us/windows/win32/fileio/file-streams
- Unicode UAX #14 (NEL): https://www.unicode.org/reports/tr14/
- Unicode UAX #9 (RLO): https://www.unicode.org/reports/tr9/

The POSIX specification page returned HTTP 403, so the POSIX statement is bounded to observed Linux behavior and the project’s existing slash/NUL model. Confidence is high for rejecting the four disputed names; medium for length limits until full inventory plus native Windows/macOS tests.

Preserved dissent:

- POSIX-only exact Git reads can distinguish colon names; rejected for a portable shared authority contract.
- Git stores NEL/RLO bytes exactly; rejected because bytes do not protect visible reviews, logs, or copied commands.
- ASCII-only is stricter but would create additional Unicode policy deltas; it needs a separate inventory/review.

## Acceptance and falsification

Reject a future candidate if any disputed path is accepted; any paired valid control is rejected; any rejection is untyped; history changes; the four old mismatches are hidden; a fifth mismatch appears; version/digest is absent, ambiguous, downgraded, or caller-selected; Unicode behavior drifts; current records exceed bounds; or native Windows/macOS reveals an uncaught alias, normalization, case, or rendering collision.

Next: implement only the versioned policy/supersession/matrix candidate, run retained and replacement matrices twice under bounds, publish manifest-last, then obtain fresh independent exact-head Safety. Metrology remains blocked.

