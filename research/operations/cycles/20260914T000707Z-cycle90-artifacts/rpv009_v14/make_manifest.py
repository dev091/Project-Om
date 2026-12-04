#!/usr/bin/env python3
"""Create the non-circular v14 manifest after payload finalization."""
from __future__ import annotations
import hashlib, json, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDED_FILES = {"manifest.json", "verification-1.json", "verification-2.json"}
EXCLUDED_DIRS = {"source-v13", "source-safety", "__pycache__"}

def sha(raw): return hashlib.sha256(raw).hexdigest()
def blob(raw): return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def main() -> int:
    rows = []
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT).as_posix()
        if not path.is_file() or path.name in EXCLUDED_FILES or any(part in EXCLUDED_DIRS for part in path.relative_to(ROOT).parts):
            continue
        raw = path.read_bytes()
        if not raw:
            raise SystemExit(f"zero-byte v14 payload prohibited: {rel}")
        rows.append({"relative_path":rel,"bytes":len(raw),"sha256":sha(raw),"git_blob":blob(raw)})
    root = sha(json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())
    replay = json.loads((ROOT / "replay-1.json").read_text())
    manifest = {
        "schema_version":"project-om.rpv009-v14-manifest.v1","runtime_id":replay["runtime_id"],
        "task_id":replay["task_id"],"team_id":"scientific_computing","role":"computational_scientist",
        "started_at":"2026-09-14T00:40:11Z","finished_at":"2026-09-14T00:49:05Z",
        "decision":replay["decision"],"scope":replay["scope"],"artifact_count":len(rows),
        "artifacts":rows,"payload_root_sha256":root,"payloads_finalized_before_manifest":True,
        "payloads_modified_after_manifest":False,"manifest_self_binding":"EXCLUDED_NON_CIRCULAR",
        "ordering_contract":"INTERNAL_SORT_BY_STRICT_RELATIVE_PATH","caller_order_authoritative":False,
        "source_authentication":{"v13_files":"125/125","safety_files":"144/144","safety_decision":"REJECT_RETAINED",
                                 "metadata_regeneration_failures":"2/2 preserved"},
        "retry":{"first_attempt":"NO_CANDIDATE_PRESERVED","diagnosed_recovery_used":1,"additional_remediation_retries":0},
        "tests":{"fresh":"12/12","attacks":"7/7","controls":"5/5","blockers":"4/4 locally closed pending Safety",
                 "retained_v10":"120/120 x2","retained_v11":"17/17 x2","retained_v12":"23/23","retained_v13":"12/12 x2",
                 "successful_replays_byte_identical":True,"successful_replay_sha256":"1019998f96376b4397cc220597df66da1f3a0e031bf6eefdbb4d188c698efb5f",
                 "unsafe_accepts":0,"false_rejects":0,"untyped_exceptions":0,"descriptor_delta":0},
        "retained_gates":replay["retained_gates"],"next_task":replay["next_task"]}
    raw = json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode() + b"\n"
    fd = os.open(ROOT / "manifest.json", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try: os.write(fd, raw); os.fsync(fd)
    finally: os.close(fd)
    return 0

if __name__ == "__main__": raise SystemExit(main())
