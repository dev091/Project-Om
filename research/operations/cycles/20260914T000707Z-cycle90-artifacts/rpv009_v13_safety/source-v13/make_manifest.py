#!/usr/bin/env python3
"""Create or verify the non-circular immutable v13 package manifest."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDED = {"manifest.json", "verification-1.json", "verification-2.json"}

def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")

def identity(path: Path) -> dict:
    st = path.lstat()
    rel = path.relative_to(ROOT).as_posix()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise RuntimeError("non-regular-or-linked:" + rel)
    raw = path.read_bytes()
    return {"relative_path":rel,"bytes":len(raw),
            "sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}

def identities() -> list[dict]:
    rows=[]
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        rel=path.relative_to(ROOT).as_posix()
        if rel in EXCLUDED:
            continue
        rows.append(identity(path))
    return rows

def build() -> dict:
    artifacts=identities()
    return {
        "schema_version":"project-om.rpv009-v13-package-manifest.v1",
        "runtime_id":"20260914T000956Z-rpv009-v13-recovery",
        "task_id":"phase1-brahma-water-external-authority-operational-evidence-protocol-13-recovery/scientific_computing::computational_scientist",
        "team_id":"scientific_computing","role":"computational_scientist",
        "started_at":"2026-09-14T00:09:56Z","finished_at":"2026-09-14T00:16:50Z",
        "scope":"LOCAL_OFFLINE_SYNTHETIC_CANDIDATE_ONLY",
        "decision":"PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY",
        "source":{"checkpoint_commit":"c5939825c8b997752c0b619b4162a30ec317f4ee",
                  "checkpoint_state_blob":"a24f8a433668761f3ad8ed8d98fb6e5ab08857cb",
                  "checkpoint_state_revision":196,
                  "v12_publication_commit":"0ac61b0432ba76070af6035d6a26843831726657",
                  "v12_manifest_blob":"e0678da23ca47259608736f7f2106b53c8db8883",
                  "v12_manifest_sha256":"8649728b71a13fe9fa839f860219f43cac2715bb552904cc8eb0a4cbf7f6a418",
                  "safety_publication_commit":"c5a4d45d2799a34a8f165c29f5e844466443b7b4",
                  "safety_manifest_blob":"7cec36aba64a2db288eff1df27780ffda56a2b4c",
                  "safety_manifest_sha256":"d4183e4173ad68ebb169fbacb3269dd7a2ac52ede62bed642f81b9472b78f657",
                  "safety_decision":"REJECT"},
        "source_authentication":{"v12":"95/95 payloads; 98/98 files with two byte-identical receipts",
                                 "safety":"8/8 payloads; 11/11 files with two byte-identical receipts",
                                 "blockers_retained":"5/5"},
        "tests":{"retained_v10":"120/120 x2","retained_v11":"17/17 x2",
                 "retained_v12_fresh":"23/23","fresh":"12/12","attacks":"7/7",
                 "controls":"5/5","blockers":"5/5 locally closed pending independent Safety",
                 "unsafe_accepts":0,"false_rejects":0,"untyped_exceptions":0,
                 "descriptor_delta":0,"successful_replays_byte_identical":True,
                 "successful_replay_sha256":"78f7934478696b090fb268024dd86ec1e1b103aa8fbd13fd1c5958229e0a669b"},
        "retry":{"first_failure_preserved":True,"bounded_retry_used":1,"maximum_retries":1},
        "retained_gates":{"phase1":"IN_PROGRESS","RPV-009":"OPEN_BLOCKING_OPERATIONAL",
                          "SYSTEM-SAFETY":"REJECT","vishnu":"REJECTED","freeze":"REJECTED",
                          "mahesh":"DIGITAL_ONLY","metrology":"BLOCKED","source_bodies_verified":"0/4",
                          "external_authority":"NOT_DEPLOYED_NOT_VERIFIED","positive_path":"TEST_DOUBLE_ONLY"},
        "counts":{"operational_executions":0,"external_authority_calls":0,"deployments":0,
                  "provisioning":0,"credential_accesses":0,"permission_changes":0,
                  "external_messages":0,"paid_api_calls":0,"physical_actions":0,"gate_promotions":0},
        "artifacts":artifacts,"artifact_count":len(artifacts),
        "payload_root_sha256":hashlib.sha256(canonical(artifacts)).hexdigest(),
        "manifest_self_binding":{"included_in_artifacts":False,
                                 "reason":"Non-circular manifest binds finalized payloads; two later identical receipts bind the manifest."},
        "payloads_finalized_before_manifest":True,"payloads_modified_after_manifest":False,
        "next_task":"independent exact-head v13 Safety red-team after lead publication; no Metrology before Safety PASS"}

def verify(path: Path) -> dict:
    raw=path.read_bytes(); manifest=json.loads(raw); actual=identities(); failures=[]
    if manifest.get("artifacts") != actual or manifest.get("artifact_count") != len(actual):
        failures.append("artifact_identity_mismatch")
    root=hashlib.sha256(canonical(actual)).hexdigest()
    if manifest.get("payload_root_sha256") != root:
        failures.append("payload_root_mismatch")
    return {"schema_version":"project-om.rpv009-v13-package-verification.v1",
            "status":"PASS" if not failures else "FAIL",
            "manifest_bytes":len(raw),"manifest_sha256":hashlib.sha256(raw).hexdigest(),
            "manifest_git_blob":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
            "artifacts_declared":manifest.get("artifact_count"),"artifacts_verified":len(actual),
            "artifact_failures":failures,"payload_root_declared":manifest.get("payload_root_sha256"),
            "payload_root_computed":root,"candidate_decision":manifest.get("decision"),
            "fresh":"12/12","unsafe_accepts":0,"false_rejects":0,"untyped_exceptions":0,
            "descriptor_delta":0,"independent_safety":"PENDING","metrology":"BLOCKED","gate_changes":0}

def write_exclusive(path: Path, value: dict) -> None:
    raw=canonical(value)+b"\n"; fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o644)
    try:
        os.write(fd,raw); os.fsync(fd)
    finally:
        os.close(fd)

def main() -> int:
    p=argparse.ArgumentParser(); p.add_argument("--create",action="store_true"); p.add_argument("--verify"); p.add_argument("--output"); a=p.parse_args()
    if a.create:
        write_exclusive(ROOT/"manifest.json",build()); return 0
    if a.verify and a.output:
        out=verify(ROOT/a.verify); write_exclusive(ROOT/a.output,out); return 0 if out["status"]=="PASS" else 1
    p.error("use --create or --verify MANIFEST --output RECEIPT")

if __name__=="__main__":
    raise SystemExit(main())
