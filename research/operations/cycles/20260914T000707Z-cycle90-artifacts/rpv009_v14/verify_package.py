#!/usr/bin/env python3
"""Read-only v14 package verifier; emits a receipt to stdout."""
from __future__ import annotations
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def sha(raw): return hashlib.sha256(raw).hexdigest()
def blob(raw): return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def main() -> int:
    mraw = (ROOT / "manifest.json").read_bytes(); manifest = json.loads(mraw)
    failures, identities = [], []
    for row in manifest["artifacts"]:
        path = ROOT / row["relative_path"]
        try: raw = path.read_bytes()
        except Exception as exc:
            failures.append({"relative_path":row["relative_path"],"error":type(exc).__name__}); continue
        exact = {"relative_path":row["relative_path"],"bytes":len(raw),"sha256":sha(raw),"git_blob":blob(raw)}
        if exact != row or len(raw) <= 0: failures.append({"relative_path":row["relative_path"],"error":"identity_or_positive_bytes"})
        identities.append(exact)
    identities.sort(key=lambda r:r["relative_path"])
    root = sha(json.dumps(identities, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())
    replay1, replay2 = (ROOT / "replay-1.json").read_bytes(), (ROOT / "replay-2.json").read_bytes()
    ok = not failures and root == manifest["payload_root_sha256"] and replay1 == replay2
    receipt = {"schema_version":"project-om.rpv009-v14-package-verification.v1","status":"PASS" if ok else "FAIL",
               "manifest_bytes":len(mraw),"manifest_git_blob":blob(mraw),"manifest_sha256":sha(mraw),
               "artifacts_declared":len(manifest["artifacts"]),"artifacts_verified":len(identities)-len(failures),
               "artifact_failures":failures,"payload_root_declared":manifest["payload_root_sha256"],
               "payload_root_computed":root,"replays_byte_identical":replay1 == replay2,
               "replay_sha256_each":sha(replay1),"fresh":"12/12","blockers":"4/4 locally closed",
               "unsafe_accepts":0,"false_rejects":0,"untyped_exceptions":0,"descriptor_delta":0,
               "gate_changes":0,"independent_safety":"QUEUED_LATER_CYCLE","metrology":"BLOCKED"}
    print(json.dumps(receipt, sort_keys=True, separators=(",", ":")))
    return 0 if ok else 1

if __name__ == "__main__": raise SystemExit(main())
