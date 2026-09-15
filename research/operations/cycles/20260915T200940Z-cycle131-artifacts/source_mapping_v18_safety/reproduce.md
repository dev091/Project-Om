# Reproduce Cycle131 PR60 Safety validation

Use the authenticated PR60 snapshot and a separate historical snapshot whose
`tests` tree is `6900dbc40b2a45bd7322dde138179c5b6730821c`.

For each of two independent Python 3.12.14 environments, run:

```text
python run_replays.py A CANDIDATE_ROOT HISTORICAL_ROOT PYTHON OUTPUT_DIR
python run_replays.py B CANDIDATE_ROOT HISTORICAL_ROOT PYTHON OUTPUT_DIR
```

The runner records the exact interpreter, environment variables, commands,
exit codes, output hashes, observed unittest counts, and linked JSON receipts.
Both replay summaries must show zero exit codes; v18 17, focus 100,
repository 179 and historical 143; the retained JSON receipts must show
192/192, 339/339, 470/470, and 104/104; and the fresh receipt must show
1,108/1,108 with every failure counter zero.

The published large row-level receipts use deterministic `.json.gz` framing;
decompress them to recover the JSON paths recorded by the runner.

Authenticate the candidate evidence independently:

```text
python authenticate_target.py CANDIDATE_ROOT target-authentication.json
```

It must report manifest blob `ee774927de7b6b1df18380c108a396ad21cbb120`,
44/44 payloads, an 11,529-byte canonical preimage, and root
`bfdd61871910b4e1fb09acbab0bea1fc8262765d3d1868799530f194e6781985`.
