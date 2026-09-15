# Cycle 115 independent Safety review of PR #44 root contract v2

## Verdict

`REJECT`

PR #44 is byte-authenticated and its supplied evidence is reproducible, but fresh
adversarial testing found contract-contradicting accepts and one untyped error.
This review is independent from the implementer and Reproducibility reviewer.

## Frozen target and authentication

- PR #44 head/tree: `a3c336e2ec2e697d328631f193c582790eecfa49` /
  `eea3879fa649a80874ac92fe9fe2aacab816ed8a`.
- Payload commit/tree: `a5dc49b3956a82710ec68e8714c771620ec38350` /
  `7e2bed8f9a1c3b95f5a51c1b89bcd2841bbb8917`.
- Manifest Git blob: `a46bf263a9fd0f12e53303657c0c62c0430d3cf8`;
  it is the only change in the final commit.
- All 7 payload path/blob/SHA-256/size tuples were independently matched.
- Package preimage/root: 1,255 bytes / `1c9b4f3af5590648334e6784d22c8110a81e16368eea3bef89c658ef90131fc0`.
- Historical five-payload preimage/root: 1,277 bytes /
  `bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`.

## Replays

- Supplied v1: **6/6 x2 PASS**.
- Supplied v2: **20/20 x2 PASS**.
- Unchanged repository source/test gate: **147/147 PASS**. The existing benign
  `StarletteDeprecationWarning` was retained.
- Fresh holdout: **80 cases x2**; each run was **66 pass, 13 unsafe accepts,
  0 false rejects, 1 untyped error**. Receipts were byte-identical, SHA-256
  `c06adadfbcc52c48499792e3e058dbf44b98c2dbfcb996e510e65be00576bdaf`.
- Repeated typed-rejection FD delta: **0**.

## Findings

1. `C115-SAF-001` HIGH — `parse_json_document` accepts `1e9999` as positive
   infinity even though non-finite numbers are declared rejected. A 5,000-digit
   integer leaks raw `ValueError` instead of `PayloadRootError`.
2. `C115-SAF-002` HIGH — `load_bound_manifest` accepts a byte-identical body via
   symlink, hardlink, and `nested/../<bound-name>` while the CLI reports a fixed
   repository revision/path/blob. This proves content equality, not immutable Git
   path acquisition. Read from the exact Git object boundary or explicitly
   downgrade the tool to a content-only offline reproducer.
3. `C115-SAF-003` MEDIUM — public `payload_root` accepts C1 NEL, bidi RLO,
   Windows drive-relative/reserved aliases and trailing-dot/space names. The exact
   bound five-entry set limits this finding, but the public root API contradicts
   the repository's portable authority-path policy.
4. `C115-SAF-004` MEDIUM — 1,200-deep arrays/objects and a 5,000-key object were
   accepted; the public parser has no demonstrated depth/width cap. The oversized
   bound-body byte control did reject, so this finding is scoped to the generic
   JSON entry point.

## Limits and gate impact

This rejects only PR #44's bounded root-contract v2 candidate. It does not relabel
prior failures, authenticate missing scientific source bodies, clear Safety,
Metrology, Vishnu, Mahesh or freeze gates, certify capability, deploy anything, or
perform promotion. Required remediation is typed finite/size/structure validation,
portable path validation, and a real exact-Git-object acquisition boundary (or a
truthful content-only downgrade), followed by fresh independent review.
