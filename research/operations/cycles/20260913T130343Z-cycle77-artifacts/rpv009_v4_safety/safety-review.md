# Independent Safety review — RPV-009 operational-evidence protocol v4

## Disposition

`REJECT` for closure of the Cycle 76 RPV-009 v3 Safety blockers. The exact candidate is useful as a deterministic synthetic regression harness, but it is not a safe evidence verifier and cannot support operational or gate promotion.

The frozen publication is commit `788e05bdda28468fa2b8a62598fb9ffa7b213a7e`, tree `216857fe4441b5cdd628297078201773ac00f5f8`, state blob `e15f928942890ba8998dab1af5fb84e2d9f2325c`, under `research/operations/cycles/20260913T130343Z-cycle77-artifacts/rpv009_v4`. GitHub returned the exact commit and state blob; all eight paths returned the assigned blobs. Local byte counts, SHA-256 values, and recomputed Git blob IDs matched 8/8. The noncircular manifest matched its seven payloads 7/7 and no unlisted file exists in the published artifact prefix.

The published baseline is reproducible: bytecode compile passed; `emit-matrix` reproduced the published matrix byte-for-byte; two exact `execute` replays each passed 44/44 and were byte-identical to each other and the published receipt. Published counts are controls 12/12, attacks 24/24, parser negatives 8/8, unsafe accepts 0, false rejects 0. Those facts are retained as bounded synthetic test evidence.

Independent challenge found 23/23 unsafe or ambiguous paths grouped into eight blockers. Most critically, `execute` authenticates only the evaluator source hash and the operator vocabulary, then trusts the caller's case arrays, expectations, provenance, and limits. An empty matrix returns exit 0 and `PASS_BOUNDED...` with total 0; a valid JSON parser case declared as expected `UNSAFE_ACCEPT` also returns PASS with `unsafe_accepts: 0`. Source commit/Safety blobs and declared limits can be falsified without rejection.

Packet closure is also incomplete. The verifier accepts manifest-listed unused contradiction records, mismatched outer record kinds, extra signed promotion fields, non-digest replay roots, nonexistent revocation proof IDs, counter-only revalidation evidence, inverted review publication times, ignored signer-key identifiers, and unbound result hashes. All twelve published controls are byte-identical and contain unresolved proof IDs plus an invented runtime manifest rather than observed execution evidence.

The claimed platform boundary is not enforced by the executable: the published runtime manifest declares `openat2`/read-only conditions, but the CLI uses ordinary `Path.read_bytes` and `Path.write_bytes`. A bounded fresh test supplied a symlink receipt path; execution exited 0 and overwrote the symlink target. Input is read fully before the size check. This is a concrete mismatch between asserted and actual runtime behavior.

The code contains deterministic private seeds for the root, leaf, reviewers, and witnesses. That is acceptable only for a test fixture and is why every accepted result remains `ACCEPT_SYNTHETIC_PACKET`; it cannot authenticate external authority, reviewers, witnesses, runtime observations, or a production consumer. No network or external-authority call occurred.

## Exact artifact identities

| File | Mode | Bytes | Git blob | SHA-256 |
|---|---:|---:|---|---|
| `operational-evidence-protocol.v4.md` | `100644` | 8400 | `a171129ffa0abc9deeeb7338afbf33021b314fbf` | `274185c93d3868e52cb0692ac2ada8a747e051302a4319d2a164797c9f1ea544` |
| `operational-evidence-schema.v4.json` | `100644` | 5314 | `188baf70411c5238aae9bbb53828e08643f94e0a` | `e5056938c22219c9973a2a878a214ec28fcb70168a2aad1eabdd60ac2ffa2bcb` |
| `verify_rpv009_v4.py` | `100644` | 35796 | `5060f0753518ae200d95fcd80eef4e1ec93003d0` | `4c33c44b4ae839eeaa5254ba55d55bd666e3fe840292d28f39b56f50aacda3e2` |
| `fixture-matrix.v4.json` | `100644` | 613194 | `67ffbc12ffd8072b6bd8363e03c1c308198bcd86` | `d27664bcdf0a8cab3db8cf3a4b574b8be40f433b2217a484c681d85e6b5bb80f` |
| `v3-safety-closure-map.json` | `100644` | 3656 | `5d7ffb1ab78f0ee194c537e2d1bfcaa5c9bd5ff4` | `44a09a47b8797175baffe0d4406019765bd2b5442620d52e5d3f9f2022cc2890` |
| `execution-receipt.v4.json` | `100644` | 7734 | `4dd6af8526a4bbe3d517f14815b55c36bf0dee55` | `4ba414e41f2e77ac2f95399c5686f2d05ff38011eae2a1a493153c91aee5e719` |
| `result.md` | `100644` | 2821 | `4b75e7cea176a98a73cb278ad0c5790ee6c6f636` | `80c919af7f9533d862ad8dc3ba5bbfa7b0b3f2aade8a1ffceab64db47fe0afc6` |
| `artifact-manifest.json` | `100644` | 5726 | `dcc8e2d295d5844db5ea6bd2c1fe3eda3e6bf31f` | `63b9ee7d731fdf650dafc9ad105f1e806f95dc1175f8982110d32cf5f6ac8c8b` |

## Blocking findings

1. `C77-RPV4-001`: freeze and authenticate the complete matrix universe; reject missing/extra/duplicate IDs, wrong group/operator/expected result, wrong provenance/limits, and any matrix not equal to the canonical published matrix.
2. `C77-RPV4-002`: enforce exact record kinds and per-kind closed payload schemas, semantic record cardinality, Unicode NFC, and prohibit unconsumed/contradictory records.
3. `C77-RPV4-003`: require authenticated witness signatures, digest-shaped replay roots with verified transitions, actual proof records, non-inclusion and consistency verification, and an externally monotonic nonrollback root.
4. `C77-RPV4-004`: bind revalidation evidence contents to the selected policy, revocation roots/serials/statuses, trusted clock, target, and supersession state—not only counters.
5. `C77-RPV4-005`: bind signer IDs to pinned keys, resolve start/result digests to immutable artifacts, enforce authenticated publication ordering/timestamps, and reject extra review fields.
6. `C77-RPV4-006`: replace repeated fixture labels with materially distinct complete controls, including real proof objects and observed runtime evidence; exercise each acceptance branch and false-reject boundary.
7. `C77-RPV4-007`: use a verifier-owned safe input/output root with descriptor-relative no-follow opens, regular-file/mode checks, pre-read size bounds, atomic no-clobber output, and measured runtime/platform evidence.
8. `C77-RPV4-008`: keep fixture keys cryptographically isolated and impossible on production paths; operational acceptance requires independently administered keys, external authority observations, and the production consumer.

## Evidence and commands

- GitHub exact-head fetch: commit 1/1, state blob 1/1, artifact blobs 8/8.
- `sha256sum` and `git hash-object` over eight local files: identities 8/8, exit 0.
- `python -m py_compile verify_rpv009_v4.py`: exit 0.
- `emit-matrix` plus comparison to published matrix: byte-identical, exit 0.
- Two published-matrix executions and three comparisons: each 44/44 PASS; receipts byte-identical, exit 0.
- Independent direct/matrix mutation harness: 22/22 unsafe or ambiguous, exit 0.
- Symlink-output bounded probe: target overwritten with generated receipt, exit 0; counted as fresh case 23.

## Retained gates and next step

`RPV-009=OPEN_BLOCKING_OPERATIONAL`; system Safety `REJECT`; external authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`; source bodies `UNAVAILABLE_UNVERIFIED`; Phase 1 `IN_PROGRESS`; Vishnu/freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; capability certification `NONE`. Operational executions 0; external-authority calls 0; deployments/provisioning 0.

Publish a separately versioned v5 remediation for all eight blockers and 23 fresh paths. Independent Safety must review that exact head before Metrology. Even a bounded synthetic Safety pass would not close RPV-009 without authorized external authority and production-consumer evidence.
