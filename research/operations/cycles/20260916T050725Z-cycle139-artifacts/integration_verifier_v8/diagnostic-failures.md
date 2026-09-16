# Preserved diagnostic failures

1. The first aggregate command addressed `test_verifier_v8.py` from the repository root, so Python could not import its sibling `verifier_v8.py`. The focused suite had already passed from its artifact directory. Correcting only the invocation directory produced 15/15.
2. The second aggregate attempt used a source copy without a repository-level `.git`, causing three integration-fixture errors at `git rev-parse HEAD`. Adding the authenticated source Git metadata produced integration 12/12 and all downstream passes. This was environment assembly, not candidate behavior.
3. A retained-v6.1 setup attempt omitted its explicit `PROJECT_OM_PR67_CHECKOUT`; five tests failed on the missing default path. Supplying the documented exact checkout and immutable inputs produced 12/12.

No acceptance run failure was discarded or relabeled as a candidate pass.
