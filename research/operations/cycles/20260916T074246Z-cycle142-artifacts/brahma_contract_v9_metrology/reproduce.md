# Reproduce Cycle142 PR71 Metrology review

Use a clean exact PR #22 target checkout at `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`, the candidate code from PR #71 head `14708e4803c020aa9193afca30e4fbc9aa0206c0`, and a clean operations authority checkout at `8610c735f62efb7b91f10813ab8f2cfbf6ee5221` with canonical origin `https://github.com/dev091/Project-Om.git`.

Run the supplied candidate commands twice, then run `fresh_metrology.py` twice. Run `missing_path_probe.py` twice with `PROJECT_ROOT`, `MATRIX_TARGET` and `MATRIX_AUTHORITY` set to those clean roots. The expected review outcome is two typed-contract violations per run: trusted leaf missing and trusted parent missing both surface `FileNotFoundError`.

No network retrieval, paid API, deployment, physical action or source-body substitution is part of this replay.
