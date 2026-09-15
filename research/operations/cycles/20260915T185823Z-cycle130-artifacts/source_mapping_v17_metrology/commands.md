# Cycle130 PR59 Metrology commands

All candidate reproduction commands were executed byte-for-byte as recorded in `test-results.json`, with their recorded relative interpreter paths, in environment A order and reverse environment B order. Exact command strings, hashes, exits, timings and output hashes are preserved in `exact-replays.json`.

The historical sealed repository command was additionally executed twice against the reconstructed bound tests tree `6900dbc40b2a45bd7322dde138179c5b6730821c`:

    python3 -m unittest discover -s tests -q

Its SHA-256 is `de8a708ee431335465b3f1959c93f4904807e1c20de08bc7aa48e6f56081253b`. With `python3` resolved through each dependency-complete Python 3.12.14 environment, both runs exited 0 and ran 143 tests, contradicting both sealed 126-test logs. Per-file static discovery independently totals 143.

Fresh adversarial harness commands:

    PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=17 TZ=UTC LC_ALL=C.UTF-8 TMPDIR=/tmp/cycle130-metrology-fresh-a ../cycle108_authority_path_v4_recovery/.venv/bin/python ../fresh_adversarial.py ../fresh-A.json
    PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=991 TZ=Pacific/Chatham LC_ALL=C.UTF-8 TMPDIR=/tmp/cycle130-metrology-fresh-b ../cycle109_authority_path_v4_metrology/.venv-exact/bin/python ../fresh_adversarial.py ../fresh-B.json

Each fresh run matched 104/104 cases with zero untyped errors; receipt hashes were identical. Cases cover canonical entry order/framing and permutations, transcript grammar, pair collection/container/cardinality/type, command/tests-tree/log/run/path/candidate mutations, contradictory counts, and deterministic output.
