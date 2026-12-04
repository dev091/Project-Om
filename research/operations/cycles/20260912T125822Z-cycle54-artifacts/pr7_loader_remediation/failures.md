# Preserved bounded failures

1. The first focused regression run after implementation was 35/36: the different-HEAD fixture moved `refs/heads/master`, while the reconstructed checkout was on the candidate branch. The production validator did reject a genuinely different HEAD; the fixture had not changed HEAD. The fixture was corrected to resolve the active symbolic branch, and the exact candidate then passed focused 36/36, affected 85/85, and full 256/256.
2. A subsequent command was invoked from the artifact directory instead of the checkout and failed before collection with `ModuleNotFoundError: No module named 'tests'`. The failed output is retained in `logs/focused-tests.log`; the corrected exact-head invocation is retained separately.
3. GitHub combined-status inspection returned HTTP 403 (`Resource not accessible by integration`). Workflow inspection returned zero runs. No CI-success claim is made.

Neither failure was relabeled as a successful run.
