# Workbench recovery validation dossier (Cycle 160)

This separately versioned candidate descends from independently reviewed PR #48
head `60e92f7e88773319335c8875dd365c355a317f9b`. It addresses only the
Cycle 159 gaps that still reproduced on that lineage.

## Frozen implementation and test identities

| Path | Git blob |
| --- | --- |
| `research/operations/evaluation-authority.json` | `1939fa3bbf5933fc7ad2426343a2846fc51817cf` |
| `research/operations/execution-source-authority.json` | `c86067daa889ecbc48daf6e53140121abfb5d2ab` |
| `src/council/execution_authority.py` | `721dadfa3dd185b6eb1a805df366563031e7ed4a` |
| `src/council/isolated_validation.py` | `b741a7553bebe88e2a53d06f63a36678b3a1d8bd` |
| `src/council/repository_trust.py` | `8b4adaf06b6e10dd041ea7cc1d98a184709ab01e` |
| `src/council/self_improvement.py` | `6f837ca8fd87e202450275a6d9f38ec8f33c32e3` |
| `tests/test_cycle160_workbench_recovery.py` | `9abe8174dc2da2b9deacb063c11f5fc2c0b94c2e` |
| `tests/test_institutional_workbench.py` | `da0e12d4231144f4ffdf1bd6c31dfb72b3c33671` |
| `.github/workflows/pr2-workbench-recovery-ci.yml` | `6dcdbd2afa26df174c7dc24ccc8596337fbb9ba4` |

## Exact-head execution evidence

Run `35185205521`, job `105085682665`, tested commit
`170a124d5a097e7277e157d9571a5181ef8aed87` / tree
`6d5beac5fad9a109e8ba1b49ab7fb9d32a690b4b` and passed:

- compileall;
- focused recovery and retained controls: 64/64;
- full discovery with `PYTHONHASHSEED=17`: 150/150;
- full discovery with `PYTHONHASHSEED=8675309`: 150/150.

The final dossier-only successor must repeat this workflow on its own exact head.
The source and test blobs above are unchanged by that metadata-only commit.

Retained failures: run `35184908762` exposed a stale schema-3 test fixture; run
`35185034070` exposed missing CI dependency installation. Both were diagnosed
and corrected without weakening or removing tests.

## Bounded conclusions

Repository-Python imports are recursively derived from exact committed bytes and
must exactly equal the immutable execution manifest. Candidate worker startup
uses Python `-I -S`. Authenticated mutable callable state is checked before and
during evaluation. Existing process-separated answer withholding, nonzero
Git-backed ledger CAS continuity, validation-reuse rejection, per-case champion
preservation and no-auto-promotion controls remain retained.

This is trusted-code provenance and logical process separation, not an
untrusted-code sandbox. Independent Safety and Metrology review of the frozen
final head remain required. No scientific/institutional capability, Phase 1
completion, Vishnu/Mahesh approval, deployment, model-weight update, or physical
execution is claimed.
