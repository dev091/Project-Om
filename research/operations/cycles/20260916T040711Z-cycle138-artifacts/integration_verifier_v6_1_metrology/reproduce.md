# Reproduce Cycle 138 verifier-v6.1 metrology review

Use exact PR #67 checkout `e93419fb95e077f5936a30074afac3e284ffba99`, exact PR #68 reviewer sources, and external authority blob `d7127b45a44594f0830c4d61f4511a5bc829ce50`.

Run the v6.1 suite, retained-v6 loader and `metrology-probes.py` once with `PYTHONHASHSEED=0 TZ=UTC LC_ALL=C`, then again with `PYTHONHASHSEED=17 TZ=America/New_York LC_ALL=C.UTF-8`. In the second environment also set hostile inherited `GIT_DIR` and `GIT_CONFIG_*` values. Run `python -m compileall -q` twice. Expected totals are 12, 6 and 10 tests per environment, direct result `{"payloads":8,"git_commands":18}`, and zero compile output.
