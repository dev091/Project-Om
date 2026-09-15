# Reproduce Cycle 126 PR #55 Safety review

From an exact checkout of PR #55 head
`496535934638c168f0ff3da978c2b9ebf1912019`, set `D` to this artifact
directory and run:

```sh
PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC python3 "$D/authenticate_target.py" "$D/target-authentication.json"
PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC python3 -m unittest tests.test_evidence_root_v13 -v
PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC python3 research/operations/cycles/20260915T133531Z-cycle126-artifacts/source_mapping_v13/retained-safety339.py "$D/retained-safety-receipt.json"
PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC python3 "$D/fresh_safety.py" "$D/fresh-receipt.json"
python3 -m unittest discover -s tests -v
```

Repeat with `PYTHONHASHSEED=17` and `TZ=Pacific/Kiritimati`. The fresh
matrix intentionally exits nonzero because 20 portable-path cases are unsafe
acceptances. The two committed expanded receipts are byte-identical.

