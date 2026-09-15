# Reproduce mapping v12 evidence-root candidate

Use Python 3.12 with PYTHONHASHSEED=0, LC_ALL=C.UTF-8, and TZ=UTC.

1. Run python3 -m unittest tests.test_evidence_root_v12 -v.
2. Run the retained Cycle 123 mapping v10 acceptance runner twice.
3. Run the exact Cycle 124 Safety 339-case script twice against unchanged v11 accounting.
4. Run python3 -m unittest discover -s tests -q twice; the second run uses hash seed 17 and Pacific/Kiritimati.
5. Run compileall over the v12 artifact and tests.

The v12 root algorithm validates the complete entry list, sorts by exact UTF-8
path bytes, emits one canonical lexical-key JSON object plus LF per entry, then
hashes the concatenated bytes with SHA-256. Each entry binds repository-relative
path, byte count, SHA-256, and Git blob SHA-1.
