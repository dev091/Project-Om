# Reproduce Cycle 120 PR #49 Safety review

Use frozen head `85e3e8a394c23c7c1af77609e3a9d97614394731` with Python 3.12, `PYTHONHASHSEED=0`, `LC_ALL=C.UTF-8`, and `TZ=UTC`.

1. Run `authenticate.py authentication.json`; require 51/51 exact payloads, exact manifest `f5bbf647f8d88046fa183d273dcb768dba82eb00`, 10,788-byte preimage, and root `5fdeb2245eba98e2232eb0a8505734ddf8698e161f763d47c87dc4e73ac57cc6`.
2. Run the candidate `run_acceptance.py` twice; each aggregate must report 2,180 successful executions and repository 62/62 twice.
3. Run `frozen235_replay.py` twice and `retained_metrology31_replay.py` twice; require byte-identical receipts and 235/235 and 31/31.
4. Run `fresh_safety.py` twice. Current exact head deterministically reports 257/260 with three unexpected lone/reversed-surrogate accepts per run.

Any identity mismatch, unsafe accept, false reject, untyped error, wrong-type hash, FD growth, outcome drift, or classification drift falsifies acceptance.
