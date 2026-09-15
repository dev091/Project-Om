# Reproduce Cycle 117 mapping v6

Check out the exact candidate payload commit and use the documented supported
Python 3.12 environment. From the repository root run:

`$SUPPORTED_PYTHON research/operations/cycles/20260915T035727Z-cycle117-artifacts/source_mapping_v6/run_acceptance.py`

The runner fixes `PYTHONHASHSEED=0`, `LC_ALL=C.UTF-8` and `TZ=UTC`,
uses a 120-second bound for each subprocess, captures combined output, and
canonicalizes repository, environment, interpreter and elapsed-time fields.
Require 2,180/2,180 successful executions; repeated replay receipts and
canonical command logs must be byte-identical. Unsafe accepts, false rejects,
untyped errors, wrong-type hash calls, descriptor delta and outcome/classification
drift must all be zero.

This is a mapping-only candidate. It does not authenticate or publish a source
body and cannot promote Phase 1, Safety, Metrology, Vishnu, Mahesh or freeze.
