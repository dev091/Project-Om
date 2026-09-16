import importlib.util
import json
import platform
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "cycle152_probe_artifact_manifest.py"
spec = importlib.util.spec_from_file_location("cycle153_reference", SOURCE)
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
        values = {
            "bytes": 1,
            "git_blob_sha1": "1" * 40,
            "mode": "100644",
            "path": "artifacts/a.txt",
            "sha256": "2" * 64,
        }
        return values[key]


class CallbackPairs:
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return iter([
            ("bytes", 1),
            ("git_blob_sha1", "1" * 40),
            ("mode", "100644"),
            ("path", "artifacts/a.txt"),
            ("sha256", "2" * 64),
        ])


class CallbackDict(dict):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def keys(self):
        type(self).callbacks += 1
        return super().keys()


class CallbackList(list):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def __bool__(self):
        type(self).callbacks += 1
        return super().__bool__()


def reset(entry):
    if hasattr(type(entry), "callbacks"):
        type(entry).callbacks = 0


def rejection(name, function, argument, expected_error):
    tracked = argument[0] if type(argument) is list and argument else argument
    reset(tracked)
    before = getattr(type(tracked), "callbacks", None)
    try:
        function(argument)
        outcome = "accepted"
        error_type = None
    except Exception as exc:
        outcome = "rejected"
        error_type = type(exc).__name__
    after = getattr(type(tracked), "callbacks", None)
    delta = None if before is None else after - before
    passed = outcome == "rejected" and error_type == expected_error and delta in (None, 0)
    return {
        "name": name,
        "outcome": outcome,
        "error_type": error_type,
        "expected_error": expected_error,
        "callbacks_delta": delta,
        "passed": passed,
    }


mapping_payload = {
    "bytes": 1,
    "git_blob_sha1": "1" * 40,
    "mode": "100644",
    "path": "artifacts/a.txt",
    "sha256": "2" * 64,
}

results = [
    rejection("root_preimage_custom_mapping", module.root_preimage, [CallbackMapping()], "TypeError"),
    rejection("root_preimage_pairs_iterable", module.root_preimage, [CallbackPairs()], "TypeError"),
    rejection("root_sha256_custom_mapping", module.root_sha256, [CallbackMapping()], "TypeError"),
    rejection("root_sha256_pairs_iterable", module.root_sha256, [CallbackPairs()], "TypeError"),
    rejection("root_preimage_dict_subclass", module.root_preimage, [CallbackDict(mapping_payload)], "TypeError"),
    rejection("root_preimage_list_subclass", module.root_preimage, CallbackList([mapping_payload]), "ValueError"),
    rejection("validate_entries_custom_mapping", lambda value: module.validate_entries(value, "entries"), [CallbackMapping()], "TypeError"),
    rejection("validate_entries_pairs_iterable", lambda value: module.validate_entries(value, "entries"), [CallbackPairs()], "TypeError"),
    rejection("root_preimage_empty", module.root_preimage, [], "ValueError"),
]

payload_entries = [
    module.identity_entry("artifacts/a.txt", b"a"),
    module.identity_entry("artifacts/b.txt", b"bb"),
]
payload_preimage = module.root_preimage(payload_entries)
payload_root, payload_bytes = module.root_sha256(payload_entries)
payload_expected = b"".join(
    (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    for entry in payload_entries
)
results.append({
    "name": "valid_payload_canonicalization",
    "passed": payload_preimage == payload_expected
    and payload_root == sha256(payload_expected).hexdigest()
    and payload_bytes == len(payload_expected),
    "root_sha256": payload_root,
    "preimage_bytes": payload_bytes,
})

changed_entries = [{
    "git_blob_sha1": "3" * 40,
    "mode": "100644",
    "path": "artifacts/a.txt",
}]
changed_preimage = module.root_preimage(changed_entries)
changed_root, changed_bytes = module.root_sha256(changed_entries)
changed_expected = (json.dumps(changed_entries[0], sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
results.append({
    "name": "valid_changed_path_canonicalization",
    "passed": changed_preimage == changed_expected
    and changed_root == sha256(changed_expected).hexdigest()
    and changed_bytes == len(changed_expected),
    "root_sha256": changed_root,
    "preimage_bytes": changed_bytes,
})

payload = {
    "classification": "LEAD_REFERENCE_FIX_PROOF",
    "exact_candidate_head": "130ab6043774af2dc78c7a7412e5d7c363a358ee",
    "python": platform.python_version(),
    "platform": platform.platform(),
    "patched_source_sha256": sha256(SOURCE.read_bytes()).hexdigest(),
    "probe_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
    "passed": all(result["passed"] for result in results),
    "case_count": len(results),
    "results": results,
}
print(json.dumps(payload, sort_keys=True, separators=(",", ":")))
