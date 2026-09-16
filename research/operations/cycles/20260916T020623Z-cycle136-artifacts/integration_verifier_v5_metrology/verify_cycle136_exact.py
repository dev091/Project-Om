from __future__ import annotations

import importlib.util
import pathlib
import sys


source = pathlib.Path("cycle136_v5/manifest_verifier_v5.py").resolve()
spec = importlib.util.spec_from_file_location("cycle136_v5_exact", source)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
raw = pathlib.Path("cycle136_v5/artifact-manifest.json").read_bytes()
print(module.verify_manifest(raw, pathlib.Path("cycle136_pr65_metrology_exact")))
