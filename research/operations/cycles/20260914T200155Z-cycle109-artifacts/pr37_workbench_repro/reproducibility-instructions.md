# Reproduction notes

1. Materialize code tree `2e5a5501648ae4146fcebd6de6a56a8068d26824`
   from candidate commit `ba43bb3a3a256b88081c804b5a4035701b75fac0`
   into two clean Git worktrees. Confirm the exact blobs listed in
   `candidate-payload-identities.json` and the candidate manifest/root.
2. Run `python -m compileall -q src examples tests`, then:
   - `python -m unittest tests.test_institutional_workbench -q`
   - `python -m unittest tests.test_institutional_workbench tests.test_workbench tests.test_self_improvement tests.test_repository_trust tests.test_improvement_integration -q`
   - `python -m unittest discover -s tests -q`
3. Generate the first 30-case holdout with `cases("holdout", 40, 30)` and
   run `python -m examples.run_institutional_evaluation` with the exact source and
   ledger-authority revision. Publish the emitted ledger and manifest into a local
   exact Git continuation.
4. Remove the candidate worker and rerun the same holdout against that sequence-2
   authority. The invocation must fail before callback execution and must not
   create its output directory. Restore the exact worker, generate
   `cases("holdout", 70, 30)`, and continue sequence 2→3.
5. Repeat steps 2–4 in the second worktree with a different `LC_ALL`, timezone and
   `PYTHONHASHSEED`. Compare evaluation bytes and logical ledger fields.
6. For C109-REP-001, compare the two independently accepted sequence-2 checkpoint
   heads produced from the same exact sequence-1 authority.
7. For C109-REP-002, change only the current worker bytes while retaining the exact
   source-revision argument and authority files. Add a harmless marker side effect,
   run a fresh holdout, and compare the executed worker blob with the exact commit
   blob. The vulnerable candidate exits 0 and reports source authentication.

All numerical holdouts are generated analytical fixtures. This procedure is for
trusted-code reproducibility testing, not a malicious-code sandbox or scientific
capability benchmark.
