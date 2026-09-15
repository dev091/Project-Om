# Reproduce Cycle 121 PR #50 Safety review

Use a clean checkout of PR #50 head `32bbc0e28ea7977024e43f6324a7e59f74da9ae1` on the supported Python 3 runtime. Set `PYTHONHASHSEED=0`, `LC_ALL=C.UTF-8`, and `TZ=UTC`.

1. Run `authenticate.py`; expect 62/62 exact identities, a 16,165-byte preimage, manifest blob `369d1c17a2fe19ff09dfc39c2e683277d99eea98`, and root `07bbd7a396c188a52143d0b494913a2a6f02b15114684df73dfa93f80eafecb0`.
2. Run the candidate `run_acceptance.py`; expect 3,272/3,272 successful executions, including repository gate 65/65 twice and frozen Cycle 120 Safety 260/260 twice.
3. Run `fresh_safety.py fresh-safety-1.json` and again for run 2; expect 325/325 each, all failure counters zero and FD delta zero.
4. Run `compare_receipts.py`; expect byte-identical canonical records and SHA-256 `6c0f7acd4a56b4e2815534f6b0395f30ce99e903dfdb662e953de831672c0ca6`.

The initial `/usr/bin/python3` replay failure is retained. It lacked the declared supported dependencies; the single retry used the inspected supported interpreter and passed. This is mapping-only software evidence and does not authenticate or publish a source body.
