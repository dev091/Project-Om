# Reproduce verifier-v6 local boundary tests

```text
PYTHONHASHSEED=0 TZ=UTC LC_ALL=C python -m unittest -v test_verifier_v6.py
python -m compileall -q verifier_v6.py test_verifier_v6.py
```

Run from the artifact directory on a supported Python 3.12 host with `/usr/bin/git` available. These tests do not substitute for exact PR #65 checkout replay or an operations-issued external authority record.
