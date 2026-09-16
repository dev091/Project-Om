# Reproduce verifier-v6.1 recovery

Inputs are exact bytes from PR #67 and the separately published operations authority.

```bash
PROJECT_OM_PR67_CHECKOUT=/abs/path/to/pr67 \
PROJECT_OM_EXTERNAL_AUTHORITY=/abs/path/to/authority.json \
  PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_verifier_v6_1.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_verifier_v6.py
python -m compileall -q verifier_v6_1.py test_verifier_v6_1.py
python -c 'import pathlib; from verifier_v6_1 import verify; print(verify(pathlib.Path("target-manifest.json").read_bytes(), pathlib.Path("/abs/path/to/authority.json").read_bytes(), pathlib.Path("/abs/path/to/pr67")))'
```

Run both suites, compileall, and the direct verification twice. The exact checkout must resolve head `e93419fb95e077f5936a30074afac3e284ffba99` and tree `caf2ce61d7a53cb6e4356a0347be6700fb5689ab`. `external-authority.json` must be fetched as exact blob `d7127b45a44594f0830c4d61f4511a5bc829ce50` from operations commit `d025cbb3446ba040730a8aa26c537d7ecf0ba78b`; it is not a candidate-controlled authentication flag.
