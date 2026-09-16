# Reproduce PR68 Safety review

Frozen inputs:
- PR68 head `693e8b3f78d883ea1cbe92113e61886bc2b2c29d`
- exact PR67 checkout `e93419fb95e077f5936a30074afac3e284ffba99`
- operations authority commit/blob `d025cbb3446ba040730a8aa26c537d7ecf0ba78b` / `d7127b45a44594f0830c4d61f4511a5bc829ce50`

```bash
export PROJECT_OM_PR67_CHECKOUT=/abs/path/to/exact-pr67
export PROJECT_OM_PR67_MANIFEST=/abs/path/to/target-manifest.json
export PROJECT_OM_EXTERNAL_AUTHORITY=/abs/path/to/external-authority.json
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_verifier_v6_1.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v test_verifier_v6.py
PYTHONDONTWRITEBYTECODE=1 python fresh-matrix.py 1
PYTHONDONTWRITEBYTECODE=1 python fresh-matrix.py 2
python -m compileall -q verifier_v6_1.py test_verifier_v6_1.py
```

The detached-authority case must be rejected before repository callbacks for acceptance. Windows reserved names, NTFS ADS syntax and Unicode noncharacters must also be typed-rejected before Repository construction.
