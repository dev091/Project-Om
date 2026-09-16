# Preserved setup and harness failures

1. Initial connector-to-file assembly added one extra trailing newline to each PR70 payload. Independent byte/blob/SHA checks detected all mismatches; the assembly was corrected and then verified 12/12 against the frozen manifest.
2. The first retained-suite setup omitted the cycle138-local `candidate_exact1` fixture, and the v6.1 command used the non-existent draft name `test_retained_v6_1.py`. This produced one import/setup failure in each retained suite. Creating the exact fixtures and invoking the actual retained file `test_verifier_v6_1.py` produced 12/12 for v7 and 12/12 for v6.1.
3. The first aggregate replay had exact commit/tree objects but omitted ordinary base blobs from the root Git store. Integration produced one failure and two errors per environment at `git show ...:research/operations/evaluation-authority.json`. Adding the already authenticated worktree blobs to the isolated object store produced 12/12 integration in both environments.
4. One follow-up command launched the fixture setup from the environment subdirectory and then launched integration from the workspace root, producing a missing-script error and three module-import errors. Re-running from the declared directories passed.
5. The first reviewer-matrix harness load did not register the dynamic module in `sys.modules`, causing a dataclass import error in both environments. Registering the module before execution fixed only the harness; both final matrices then completed 16 cases each.

No candidate-behavior failure was discarded or relabeled as a pass. All failures above were setup or reviewer-harness assembly errors and remain part of the evidence record.
