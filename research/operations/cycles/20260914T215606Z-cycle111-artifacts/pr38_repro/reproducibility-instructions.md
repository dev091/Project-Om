# Cycle 111 PR #38 bounded reproducibility instructions

Review only exact commit `236a7579f7bafbc3c0a4fa89313c1b289fda78f0`
and require tree `d44e1a57ee636a13e3743e604af60e1a96c0f350` before execution.

1. Verify the checkout is clean and `git write-tree` equals the required tree.
2. Run `python -m compileall -q src examples tests`.
3. Run `python -m unittest tests.test_institutional_workbench -v` twice, once
   normally and once with benign `TZ=Pacific/Honolulu`, `LC_ALL=C`, and
   `PYTHONHASHSEED=271` settings.
4. Run `python -m unittest discover -s tests -p 'test_*.py'` twice under the
   same two environments.
5. In a disposable exact-tree checkout, assert that a changed worker is rejected
   before its marker or output is created and that a reused validation digest is
   rejected before the patched scoring callback runs.
6. With disposable trusted fixture workers, call `evaluate_candidate_process`
   directly and require typed failures for stdout above 128 bytes, stderr above
   128 bytes, and a worker exceeding a 0.05 second timeout.

These checks assess bounded trusted-code reproducibility. They do not provide an
untrusted-code sandbox, scientific capability certification, model training, or
production promotion.
