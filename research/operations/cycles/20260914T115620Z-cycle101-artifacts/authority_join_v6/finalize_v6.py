#!/usr/bin/env python3
"""Create deterministic v6 identity and manifest records (manifest last)."""
from __future__ import annotations
import hashlib, json, os, stat
from pathlib import Path

ROOT=Path(__file__).resolve().parent
MANIFEST=ROOT/"artifact-manifest.json"
IDENTITIES=ROOT/"artifact-identities.json"

def git_blob(data:bytes)->str:
    return hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\0"+data).hexdigest()

def identity(path:Path)->dict[str,object]:
    data=path.read_bytes()
    mode="100755" if os.lstat(path).st_mode & stat.S_IXUSR else "100644"
    return {"path":path.name,"mode":mode,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"git_blob":git_blob(data)}

core=[
    "validate_authority_join_v6.py","cases.v6.json",
    "repository-authority-index.v6.json","authority-join.v6.json","rights-matrix.v6.json",
    "candidate-run-1.json","candidate-run-2.json",
    "prior92-run-1.json","prior92-run-2.json",
    "fresh67-run-1.json","fresh67-run-2.json",
    "fresh31-run-1.json","fresh31-run-2.json",
    "result.json","result.md","provenance.json","v6-regression-inventory.json",
]
identities={
    "schema_version":"project-om.authority-join-v6-core-identities.v1",
    "candidate_id":"C101-AUTHORITY-JOIN-V6",
    "source_operations_head":"0ba490b9a9975c72ad15b6ed012614ad5d76da67",
    "files":[identity(ROOT/name) for name in core],
}
IDENTITIES.write_text(json.dumps(identities,indent=2,sort_keys=True)+"\n",encoding="utf-8")
payloads=[
    identity(path) for path in sorted(ROOT.iterdir(),key=lambda p:p.name)
    if path.is_file() and path.name not in {MANIFEST.name, "finalize-output.json"}
]
root=hashlib.sha256(json.dumps(payloads,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode("utf-8")).hexdigest()
manifest={
    "schema_version":"project-om.authority-join-v6-artifact-manifest.v1",
    "candidate_id":"C101-AUTHORITY-JOIN-V6",
    "source_operations_head":"0ba490b9a9975c72ad15b6ed012614ad5d76da67",
    "lifecycle_start_commit":"8993eb9c3ae724869cd6832d7ec366c4afc89621",
    "v5_candidate_head":"a9c38489f1556254e41b1bfc2e1ee608e6b5fa93",
    "v5_safety_head":"2a86d00ddadd147cb1162336acacaaf2dbbe9c0d",
    "payload_count":len(payloads),
    "payload_root_sha256":root,
    "payload_root_algorithm":"sha256(canonical-json(payloads)); sort_keys=true; separators=(',',':'); ensure_ascii=false; allow_nan=false",
    "payloads":payloads,
    "manifest_self_excluded":True,
    "non_payload_files":["artifact-manifest.json","finalize-output.json"],
    "generated_at":"2026-09-14T12:10:54Z",
    "gate_boundary":{"source_bodies_authenticated":"0/4","raw_bodies_published":0,"gate_promotions":0,"phase1":"IN_PROGRESS"},
}
MANIFEST.write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
print(json.dumps({"payload_count":len(payloads),"payload_root_sha256":root,"manifest":identity(MANIFEST)},sort_keys=True))
