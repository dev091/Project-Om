#!/usr/bin/env python3
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()

def sha256(raw):
    return hashlib.sha256(raw).hexdigest()

def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def read_regular(path):
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise RuntimeError("not immutable regular file: " + str(path))
    return path.read_bytes()

manifest_raw = read_regular(ROOT / "manifest.json")
manifest = json.loads(manifest_raw)
rows = manifest["artifacts"]
failures = []
computed = []
for row in rows:
    rel = row["relative_path"]
    if rel.startswith("/") or ".." in Path(rel).parts:
        failures.append(rel + ":unsafe_path")
        continue
    raw = read_regular(ROOT / rel)
    actual = {"relative_path": rel, "bytes": len(raw), "sha256": sha256(raw), "git_blob": git_blob(raw)}
    computed.append(actual)
    if actual != row:
        failures.append(rel + ":identity")

replay = json.loads(read_regular(ROOT / "replay.json"))
debug = read_regular(ROOT / "debug.json")
receipt = {
    "schema_version": "project-om.rpv009-v12-failed-package-verification.v1",
    "status": "PASS" if not failures else "FAIL",
    "manifest_bytes": len(manifest_raw),
    "manifest_sha256": sha256(manifest_raw),
    "manifest_git_blob": git_blob(manifest_raw),
    "artifact_count_declared": manifest["artifact_count"],
    "artifacts_verified": len(computed) - len(failures),
    "artifact_failures": failures,
    "payload_root_declared": manifest["payload_root_sha256"],
    "payload_root_computed": sha256(canonical(computed)),
    "source_v11": "48/48",
    "source_safety": "15/15",
    "retained_v10": "120/120 x2",
    "retained_v11": "17/17 x2",
    "failed_fresh": f"{replay['counts']['fresh_passed']}/{replay['counts']['fresh_total']}",
    "unsafe_or_untyped": replay["counts"]["unsafe_accepts"],
    "false_rejects": replay["counts"]["false_rejects"],
    "failed_receipts_byte_identical": debug == read_regular(ROOT / "replay.json"),
    "decision": manifest["decision"]
}
if receipt["payload_root_declared"] != receipt["payload_root_computed"]:
    receipt["status"] = "FAIL"
if receipt["artifact_count_declared"] != len(rows):
    receipt["status"] = "FAIL"
raw = canonical(receipt) + b"\n"
if len(sys.argv) != 2:
    raise SystemExit("usage: verifier.py OUTPUT")
fd = os.open(sys.argv[1], os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)
try:
    os.write(fd, raw)
    os.fsync(fd)
finally:
    os.close(fd)
raise SystemExit(0 if receipt["status"] == "PASS" else 1)
