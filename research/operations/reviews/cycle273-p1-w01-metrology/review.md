# Cycle 273 P1-W01 independent metrology review

- Task: `P1-W01`
- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle273_pr235_metrology_review`
- Started: `2026-09-21T06:30:00Z`
- Completed: `2026-09-21T06:40:03Z`
- Status: `COMPLETED`
- Verdict: **ACCEPT** for the bounded P1-W01 workbench recovery at the exact frozen target below.

## Frozen target and independence

- Draft PR: `#235` (`open`, `draft`, `unmerged` at review)
- Base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Head: `a760e8bcfea06c56db2925655dfc29d2bffa04f1`
- Tree: `090bb65ae806eac93aa65d2377dea8855150222f`
- Immutable operations anchor: `df77f7ba8a7ffd67b9da518dc51eeee578878822`
- Anchor path / blob: `research/operations/workbench/anchors/cycle273.json` / `dcd265dd71f9e9b62bedbb35945a0fa47cf2f99a`
- Receipt commit / blob: `c4c2044a949d618da8edbfdc9de8a111e511d330` / `ef37cf37218d85aeaeb46b1bfc244f8a4a24dd66`
- CI artifact: `10624876966`, SHA-256 `823b71fcfb8731f4255a8e9aba0c1cde8036461f196e87abbae72c7d699c362c`

This review did not modify the PR, source tree, case allocation, nonce, claim, receipt, or anchor. It did not consume a nonce and did not merge or force-push. PR metadata and the exact commit identity were read from GitHub. The fresh local replay was made from an isolated repository reconstruction whose tree was independently equal to the frozen GitHub tree; its local reconstruction commit ID was `8072321d3945f0b87598d3e022240be5b5ad469e`, so commit metadata was not treated as a second copy of GitHub authority. Exact-head execution provenance instead comes from the authenticated artifact and anchored receipt.

## Independent execution evidence

The isolated checkout was clean before and after the replay. Python bytecode was redirected outside the checkout.

Commands:

```text
python -m unittest tests.test_protected_evaluation tests.test_operations_receipt tests.test_repository_trust -v
python -m unittest discover -s tests -p 'test_*.py' -v
python -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=. python ../cycle273-pr235-review-evidence-r1/run_matrix.py
sha256sum cycle273-pr235-artifact.zip
unzip -t cycle273-pr235-artifact.zip
(cd cycle273-pr235-artifact && sha256sum -c outer-checksums.sha256)
```

Results:

- Focused boundary suite: `29/29` PASS.
- Full repository gate: `163/163` PASS twice; each run had the same `3` authenticated-remote-only skips.
- Exact Cycle 272 `ledger_sequence: true` attack: rejected at the file-level semantic loader.
- Recursive exact-primitive challenge matrix: `746/746` PASS, false accepts `0`, false rejects `0`.
- The matrix covered every declared authority, ledger-head, and evaluation field, including nested objects, list element schemas, nullable-number behavior, exact field sets, booleans versus integers, integers versus floats, strings, nulls, containers, and non-finite numbers.
- Artifact ZIP: `48,693` bytes, `42` files, archive integrity PASS.
- Artifact outer checksums: `41/41` PASS. Protected inner checksums: `15/15` PASS.
- Artifact source head/tree, source and operations pre/post clean captures, receipt-verifier output, production output, and checksum indexes agree with the anchor.
- Receipt SHA-256: `9a91a00528acc648a1959f7c2925c644d809f4abd8f7bb942819f15ad44cfae1`; receipt size `1,167` bytes.
- Receipt-to-anchor cross-binding PASS: authenticated origin `https://github.com/dev091/Project-Om.git`, reserved head `e12137da0a907a1d04872f79975c7fe21a55c1b6`, claim `2e89201bc0f53ef7cda96d0f03a9c4f168930265`, receipt `c4c2044a949d618da8edbfdc9de8a111e511d330`, ledger sequence `4 -> 5`, ledger head `3294fe071b5c71998627785577cec0ac9ed07bdb98f19fc3ff7b3f71db5d7d0b`.

Relevant retained log digests:

- focused: `540b498e57ecea6ce64375fcf0883badd3620bc9d183cf69bbcacdb18b4be7a0`
- full run 1: `c7b8227b732c2ea623302b55265d0c5a7cc5d766e18f3fc100c0e4b5f098c9c9`
- full run 2: `a25fe787fcf78103863c65540ddb1ef30ed0e42911f189b015fc2eaf10f156c3`
- primitive matrix: `c7ea687a69769dbb915506db9a29d1b89be609557f6f987594e79a25ad835bcb`
- artifact verification: `6bd27192a2c31159f51d2b532d4397c471086299fe38000b056c6d412814f0ca`
- control-plane verification: `2a59f0410339787d726173be1374753049371fd3a41daa9091c30af2b82faf31`
- clean post-status: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

## Boundary findings

The Cycle 272 failure is closed at the declared schema boundary: Python subtype coercion is no longer accepted for semantic evidence. Exact `type(...)` checks, finite-number checks, recursive object/list validation, and exact field sets all failed closed in the independent matrix without rejecting their declared valid forms.

The focused suite also replayed the safe no-remote, allocation replay/overlap, dependency closure, forged identity, mutable configuration, candidate reference-isolation, per-case non-regression, output/time limit, and source reauthentication boundaries. Creating live replay or sibling claims would mutate the authenticated single-writer control plane and consume repository-issued identities, so those attacks were not re-executed by this read-only reviewer. Their retained exact-head production evidence was independently checked through the non-forced `4 -> 5` claim, receipt, remote-origin binding, and immutable anchor. The three remote-only unit tests remained explicitly skipped locally and are not counted as independent local passes.

The artifact reports a development-only relative error reduction of `0.6041187469859503`, `30/30` wins and `0` validation regressions on the stated public fixture. This is model output for that workload, not scientific or institutional capability certification. `production_promotion_performed=false` and `scientific_capability_certified=false` remain required and were retained.

## Acceptance and falsification

**ACCEPT** only for P1-W01 at PR #235 head `a760e8bcfea06c56db2925655dfc29d2bffa04f1`, tree `090bb65ae806eac93aa65d2377dea8855150222f`, and anchor `df77f7ba8a7ffd67b9da518dc51eeee578878822`. The verdict does not transfer to later commits, another artifact, another allocation, another receipt, or a different operations head.

Falsify this acceptance if any declared primitive confusion is accepted; a declared valid representation is rejected; the PR head/tree moves; a checksum, receipt, origin, ancestry, nonce, ledger parent, anchor, callable/config/dependency identity, case-level history, reference-isolation boundary, time/output bound, or clean-checkout proof fails; a validation regression is hidden; or the bounded development result is relabeled as production promotion or scientific capability.

Phase 1 remains `IN_PROGRESS`; this review does not clear missing source bodies, Vishnu, Mahesh, or combined-integration gates.
