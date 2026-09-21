# Phase 1 reviewed-head integration packet — Cycle 276

## Frozen inputs

- Prior PR #3 head (first parent): `4570401836b43e0dffd812e547bb08123721bb83`.
- Independently reviewed PR #1 contract head: `934fc0194b014b65588191f61ec698ffe1d864d0`.
- Independently accepted source/run trust recovery PR #229:
  `bb177013ba9488a53ceeb086f535fc6b1593618c`.
- Independently accepted evaluator/workbench recovery PR #235:
  `a760e8bcfea06c56db2925655dfc29d2bffa04f1`.
- PR #235 immutable evidence anchor:
  `df77f7ba8a7ffd67b9da518dc51eeee578878822`.
- Operations acceptance checkpoints: Cycle 265
  `3c4100394333a093ea7c1b7db9190a8c8a968665` and Cycle 273
  `d5c81de68ede1f5b11c39ff3a1e5c9b7c999dbe3`.

The integration commit retains PR #3 as first parent and the exact PR #1,
PR #229 and PR #235 heads as additional parents. Source branches and main are
not rewritten or merged. All integration publication must be a non-forced
fast-forward of the existing PR #3 branch.

## Mapping and supersession rule

`validation/phase1-integration-source-map.json` is the machine-readable
path/blob inventory. Disjoint reviewed paths reuse their exact source blobs.
Four paths changed in both accepted recovery heads and therefore require an
explicit combined blob:

- `research/operations/evaluation-authority.json`
- `src/council/repository_trust.py`
- `src/council/workbench.py`
- `tests/test_workbench.py`

The combined authority schema is `2.2`: it retains PR #229's
repository-owned workflow/task contracts and PR #235's fixed case allocation,
complete dependency closure, protected evaluation, ledger/receipt identity and
exact primitive-type checks. The integrated workbench is a three-way merge
against original PR #2, not a wholesale choice of one recovery. Superseded
Cycle 265 and Cycle 273 workflows remain historical reviewed inputs; the exact
integration workflow is separately bound for this candidate.

The retained PR #3 integration tests are modified only where accepted PR #235
changed protected-candidate and operations-root contracts. Their pinned blob
inventory names the mapped reviewed bytes.

Cycle 275 treats `tests/test_cycle255_controller_cache.py` as the fifth
explicit combined integration path. Its YAML-aware contract requires every
Python-bearing step to use a unique external absolute cache bound to the exact
PR/push head, and rejects omission, repository-local/relative paths, incorrect
or unexpanded SHA substitutions, and unsafe cache reuse. The exact committed
workflow bytes and clean-checkout proof remain mandatory. The single bounded
recovery also repins the retained parallel integration assertion to the newly
generated Cycle 275 authority blob; the prior expected blob remains in history. The repository CI workflow also
checks out the exact PR head, fetches the authenticated operations branch and
isolates compile/test bytecode caches; a synthetic merge revision cannot mint
authority for an unregistered source head.

Cycle 279 adds a separately versioned, private package-verifier diagnostic.
The production `run_batch` boundary still calls the boolean verifier and emits
the unchanged generic fail-closed error.  A private test helper alone can retain
failed staging bytes and one finite clause code; the public function has no
parameter or environment escape hatch for that behavior.  Table-driven
regressions cover report/checkpoint, artifact closure/path/hash, transcript,
cache-receipt, task-receipt and output boundaries.  A controlled second-call
cache-receipt fault proves the otherwise-deleted staging package is retained in
test mode with `cache_receipt`, without accepting any caller-supplied evidence.
This diagnostic does not identify or repair the unresolved Cycle 277/278
nondeterministic mismatch, and therefore does not make integration review-ready.

## Required validation

1. Verify every reviewed changed path is present in the source map with no
   omission; exact blobs must match their frozen heads unless marked combined.
2. Authenticate the committed authority, source bytes, fixed allocation,
   task/workflow contracts and protected evaluation boundaries.
3. Run focused trust, workbench, PNA, evidence, operations, water and parallel
   integration suites.
4. Compile source/examples, import the application, reproduce the checked water
   output byte-for-byte, run the full suite and prove the checkout remains clean.
5. Inspect the completed exact-head CI logs and retained checksum artifact.
6. Obtain an independent exact-head integration review before acceptance.

Any missing path, stale blob, conflict marker, false acceptance, failed test,
dirty checkout or non-reproducible golden rejects this candidate. Historical
failures remain failures.

## Boundaries

This is bounded software integration only. It does not merge main, deploy
services, certify scientific or institutional capability, prove arbitrary
matter creation or authorize physical work. Phase 1 remains `IN_PROGRESS`;
source bodies remain `0/4` verified, Vishnu is `NOT_GRANTED`, and Mahesh is
`DIGITAL_ONLY`.

## Cycle 276 deterministic cache-snapshot recovery

- Starting PR #3 head: `7edaa9530dc9f51f332d4898d3c486789cb2c228`; accepted PR #229 and PR #235 inputs remain frozen.
- Cycle 275's seed-23 contradiction was reproduced as a monitor observation race: a retry could discover the resource ceiling without committing its measured counters, while slow CPython atomic pyc publication could be classified as an unrelated identity change.
- The recovery commits retry-observed counters before raising, re-samples a final unexplained child change for a resource breach, and permits only the same-inode, non-shrinking CPython temporary-pyc to final-pyc rename.
- New regressions retain entry/byte ceilings and reject device, link-count, and size-regression substitutions. Integration remains review-pending until exact-head gates pass.

## Cycle 277 authority-publication closure recovery

- Starting PR #3 head: `83472ddf4f817f927dac3c0e109b377a371ec7d6`; accepted PR #229 and PR #235 inputs remain frozen.
- The repository-derived publisher now builds the source-authority record directly from a verifier-minted `RepositoryAuthority`, includes the manifest pointer path, and includes the manifest's exact path/blob/SHA-256/byte identity alongside every manifest-listed file.
- Deterministic regressions reject a missing manifest pointer path and a missing manifest-self required-file entry before publication.
- The retained parallel integration pins are derived from the current committed manifest, workbench and workbench-test blobs. Cycle 276 cache-snapshot behavior and its attack regressions are preserved.
- This remains a review candidate. Exact-head CI, immutable evidence inspection and independent review are still required before integration acceptance.
