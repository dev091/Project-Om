# Exact commands

Frozen candidate and authority topology were read with explicit absolute repositories and a closed Git environment (`PATH=/usr/bin:/bin`, `HOME=/nonexistent`, `GIT_CONFIG_NOSYSTEM=1`, `GIT_CONFIG_GLOBAL=/dev/null`, `GIT_OPTIONAL_LOCKS=0`, `GIT_TERMINAL_PROMPT=0`, `GIT_PROTOCOL_FROM_USER=0`).

Authority loader command sequence (exactly three Git commands):

```text
/usr/bin/git --git-dir=<ops>/.git --work-tree=<ops> rev-parse d025cbb3446ba040730a8aa26c537d7ecf0ba78b^{commit}
/usr/bin/git --git-dir=<ops>/.git --work-tree=<ops> ls-tree -z d025cbb3446ba040730a8aa26c537d7ecf0ba78b -- research/operations/authorities/20260916T025659Z-pr67-verifier-v6-authority.json
/usr/bin/git --git-dir=<ops>/.git --work-tree=<ops> cat-file blob d7127b45a44594f0830c4d61f4511a5bc829ce50
```

Each environment ran the following acceptance sequence once; together they are the required two executions:

```text
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_verifier_v7.py
PYTHONDONTWRITEBYTECODE=1 PROJECT_OM_PR67_CHECKOUT=<pr67> PROJECT_OM_PR67_MANIFEST=<manifest> PROJECT_OM_EXTERNAL_AUTHORITY=<authority> python -m unittest -v test_retained_v6_1.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_phase1_combined tests.test_phase1_parallel_combined tests.test_improvement_integration
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_evidence_root_v12 tests.test_evidence_root_v13 tests.test_evidence_root_v14 tests.test_evidence_root_v15
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_workbench
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_council_startup
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests
PYTHONDONTWRITEBYTECODE=1 python -c 'read manifest blob b0741379... from exact PR68 repository; print(verifier_v7.verify(manifest, exact_ops, exact_candidate))'
PYTHONDONTWRITEBYTECODE=1 python -m compileall -q verifier_v7.py test_verifier_v7.py
```

Environment A: `PYTHONHASHSEED=0`, `TZ=UTC`, `LC_ALL=C.UTF-8`, distinct `TMPDIR` and fresh source copy. Environment B: `PYTHONHASHSEED=8675309`, `TZ=Pacific/Kiritimati`, `LC_ALL=C`, distinct `TMPDIR`, fresh source copy, fresh operations/PR67/PR68/PR69 Git object stores.

The independent recomputation additionally used `rev-parse`, `ls-tree -r -z`, `cat-file blob`, and `diff-tree --no-commit-id --name-status -r` against the exact PR69 object store. `recompute_pr69.py` was executed twice and emitted byte-identical JSON (SHA-256 `8665ecaf7d6c73b68ca2255b3f11e49722af24255d1145721c766b1bc3772457`).

The fresh contradiction runner was executed in both environments. It tested terminal-LF framing, payload order with recomputed root, payload-set removal with recomputed root, authority-body substitution, wrong-head topology, hostile Git environment, and caller-supplied authority argument.
