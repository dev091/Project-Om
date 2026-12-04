# Executed commands and reads

All commands were bounded, offline, and read-only against the reviewed source snapshot. The snapshot itself is excluded from the review package.

1. Read exact `AGENTS.md`, `skills/research-council/SKILL.md`, and `skills/workbench/SKILL.md` from the candidate content.
2. Read PR #7, target commit, target recursive tree, source-body commit, basis commit, four source bodies, authority, and package via authenticated GitHub connector calls.
3. Built a temporary clean local snapshot from the 110 authenticated blobs; `git write-tree` produced exact target tree `2d513d923c361199d46bc6c7dbb27cd5c639808c`.
4. Compared every local path, blob SHA-1, and byte size with the recursive GitHub tree: 110/110 match.
5. Executed `PYTHONDONTWRITEBYTECODE=1 python review_matrix.py --root <temporary-snapshot>`.
6. Executed `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v tests.test_water_source_package` — 27/27 PASS.
7. Executed `PYTHONDONTWRITEBYTECODE=1 python -m unittest -v tests.test_water_source_package tests.test_water_reference tests.test_evidence_contract tests.test_pna_contract` — 76/76 PASS.
8. Executed `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -v -s tests` — 247/247 PASS.
9. Executed `PYTHONDONTWRITEBYTECODE=1 python research/evidence/water/v2/validate_package.py` — exact package accepted with `scientific_truth_certified=false` and `physical_capability_certified=false`.

The first matrix invocation used workspace-relative artifact paths from inside the temporary snapshot and failed before evaluation. That failure is retained in `logs/initial-matrix-command-failure.log`; a single corrected invocation used absolute artifact paths. Two harness-reporting/path spelling mistakes and their corrections are retained in the package.
