"""Replay Cycle152 root-helper callbacks against one explicit source file."""

import importlib.util
import json
from hashlib import sha256
from pathlib import Path
import sys

source = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("cycle154_target", source)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


class CallbackMapping:
    callbacks = 0

    def keys(self):
        type(self).callbacks += 1
        return ("bytes", "git_blob_sha1", "mode", "path", "sha256")

    def __getitem__(self, key):
        type(self).callbacks += 1
        return {
            "bytes": 1,
            "git_blob_sha1": "1" * 40,
            "mode": "100644",
            "path": "artifacts/a.txt",
            "sha256": "2" * 64,
        }[key]


class CallbackPairs:
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return iter(
            [
                ("bytes", 1),
                ("git_blob_sha1", "1" * 40),
                ("mode", "100644"),
                ("path", "artifacts/a.txt"),
                ("sha256", "2" * 64),
            ]
        )


def run(name, function, entry):
    type(entry).callbacks = 0
    try:
        function([entry])
        outcome, error = "accepted", None
    except Exception as exc:
        outcome, error = "rejected", type(exc).__name__
    return {
        "name": name,
        "outcome": outcome,
        "error_type": error,
        "callbacks": type(entry).callbacks,
    }


cases = []
for helper in (module.root_preimage, module.root_sha256):
    cases.append(run(f"{helper.__name__}_mapping", helper, CallbackMapping()))
    cases.append(run(f"{helper.__name__}_pairs", helper, CallbackPairs()))
for entry in (CallbackMapping(), CallbackPairs()):
    cases.append(
        run(
            f"validate_entries_{type(entry).__name__}",
            lambda value: module.validate_entries(value, "entries"),
            entry,
        )
    )

print(
    json.dumps(
        {
            "source": str(source),
            "source_sha256": sha256(source.read_bytes()).hexdigest(),
            "cases": cases,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
)
