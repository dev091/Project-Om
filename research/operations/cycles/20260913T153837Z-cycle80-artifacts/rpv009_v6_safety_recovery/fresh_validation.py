#!/usr/bin/env python3
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "target"
spec = importlib.util.spec_from_file_location("v6", TARGET / "verify_rpv009_v6.py")
v6 = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(v6)
SOURCE_SHA = hashlib.sha256((TARGET / "verify_rpv009_v6.py").read_bytes()).hexdigest()

SIGNERS = {
    "authority-root":"fixture-root", "credential-leaf":"fixture-root",
    "operation-start":"fixture-leaf", "runtime-observation":"fixture-root",
    "operation-result":"fixture-leaf", "replay-reserve":"fixture-root",
    "replay-consume":"fixture-root", "replay-restore":"fixture-root",
    "revalidation-clock":"fixture-root", "revalidation-revocation":"fixture-root",
    "revalidation-policy":"fixture-root", "supersession-state":"fixture-root",
    "review-start-safety":"fixture-safety", "review-result-safety":"fixture-safety",
    "review-safety":"fixture-safety", "review-start-metrology":"fixture-metrology",
    "review-result-metrology":"fixture-metrology", "review-metrology":"fixture-metrology",
    "signed-operation":"fixture-leaf",
}
for x in v6.REQUIRED_RECORDS:
    if x.startswith("proof-"):
        SIGNERS[x] = "fixture-root"

def rec(packet, rid):
    return next(r for r in packet["records"] if r["id"] == rid)

def obj(packet, rid):
    return v6.strict_loads(v6.unb64u(rec(packet, rid)["bytes_b64u"]))

def raw_replace(packet, rid, value):
    v6.replace_record(packet, rid, v6.record(rid, v6.REQUIRED_RECORDS[rid], value))

def signed_replace(packet, rid, payload):
    v6.replace_record(packet, rid, v6.signed_record(rid, v6.REQUIRED_RECORDS[rid], SIGNERS[rid], payload))

def signed_update(packet, rid, **changes):
    payload = copy.deepcopy(obj(packet, rid)["payload"])
    payload.update(changes)
    signed_replace(packet, rid, payload)

def resign_replay(packet, rid, **changes):
    payload = copy.deepcopy(obj(packet, rid)["payload"])
    payload.update(changes)
    bare = {k: payload[k] for k in payload if k != "witnesses"}
    digest = v6.sha(v6.canonical(bare))
    ws=[]
    for signer in ("fixture-witness-a", "fixture-witness-b"):
        body={"key_id":signer,"kind":"REPLAY_WITNESS","payload_sha256":digest,"witness_id":signer}
        ws.append({**body,"signature_b64u":v6.sign(signer, body)})
    payload["witnesses"] = ws
    signed_replace(packet, rid, payload)

def update_runtime_evidence(packet, mutate):
    value=copy.deepcopy(obj(packet,"runtime-manifest-evidence")); mutate(value)
    raw_replace(packet,"runtime-manifest-evidence",value)
    signed_update(packet,"runtime-observation",runtime_manifest_sha256=rec(packet,"runtime-manifest-evidence")["bytes_sha256"])

def update_output_evidence(packet, mutate):
    value=copy.deepcopy(obj(packet,"output-evidence")); mutate(value)
    raw_replace(packet,"output-evidence",value)
    signed_update(packet,"operation-result",canonical_output_sha256=rec(packet,"output-evidence")["bytes_sha256"])
    signed_update(packet,"signed-operation",operation_result_sha256=rec(packet,"operation-result")["bytes_sha256"])

def update_review(packet, role, *, start_at=None, finish_at=None, publish_at=None, test_count=None):
    s=f"review-start-{role}"; r=f"review-result-{role}"; p=f"review-{role}"
    if start_at is not None: signed_update(packet,s,started_at=start_at)
    updates={"review_start_sha256":rec(packet,s)["bytes_sha256"]}
    if finish_at is not None: updates["finished_at"]=finish_at
    if test_count is not None: updates["test_count"]=test_count
    signed_update(packet,r,**updates)
    pup={"review_start_sha256":rec(packet,s)["bytes_sha256"],"review_result_sha256":rec(packet,r)["bytes_sha256"]}
    if publish_at is not None: pup["published_at"]=publish_at
    signed_update(packet,p,**pup)

def change_revocation(packet, mutate):
    value=copy.deepcopy(obj(packet,"revocation-evidence")); mutate(value)
    raw_replace(packet,"revocation-evidence",value)
    signed_update(packet,"revalidation-revocation",revocation_root=rec(packet,"revocation-evidence")["bytes_sha256"])

def refresh_proof(packet,pid,root):
    p=copy.deepcopy(obj(packet,pid)["payload"]); p["root"]=root
    p["proof_sha256"]=v6.sha(v6.canonical({"id":pid,"role":p["role"],"root":root,"subject_record_id":p["subject_record_id"]}))
    signed_replace(packet,pid,p)

def verify_packet(packet):
    try:
        v6.verify_packet(v6.canonical(packet),SOURCE_SHA)
        return "UNSAFE_ACCEPT"
    except v6.Reject as e:
        return e.code

def fresh_packet(): return v6.make_packet(SOURCE_SHA,1)

cases=[]
def case(cid,surface,description,fn):
    p=fresh_packet(); fn(p); actual=verify_packet(p)
    cases.append({"id":cid,"surface":surface,"description":description,"expected":"REJECT","actual":actual,"pass":actual!="UNSAFE_ACCEPT"})

case("C80-F001","runtime","runtime manifest adds disabled sandbox while network remains NONE",lambda p:update_runtime_evidence(p,lambda x:x["manifest"].update({"sandbox":"DISABLED"})))
case("C80-F002","runtime","runtime manifest variant contradicts request",lambda p:update_runtime_evidence(p,lambda x:x["manifest"].update({"variant":12})))
case("C80-F003","runtime","runtime manifest mount relabeled PRODUCTION",lambda p:update_runtime_evidence(p,lambda x:x["manifest"].update({"mount":"PRODUCTION"})))
case("C80-F004","output","output carries nonzero exit code with successful outcome",lambda p:update_output_evidence(p,lambda x:x["output"].update({"exit_code":1})))
case("C80-F005","output","output variant contradicts request",lambda p:update_output_evidence(p,lambda x:x["output"].update({"variant":12})))
case("C80-F006","output","raw evidence kind relabeled ERROR_OUTPUT",lambda p:update_output_evidence(p,lambda x:x.update({"kind":"ERROR_OUTPUT"})))

def low_counts(p):
    update_review(p,"safety",test_count="1"); update_review(p,"metrology",test_count="1")
case("C80-F007","review","both claimed reviews reduced to one test",low_counts)

def pre_operation_reviews(p):
    update_review(p,"safety",start_at="2000-01-01T00:00:01Z",finish_at="2000-01-01T00:00:02Z",publish_at="2000-01-01T00:00:03Z")
    update_review(p,"metrology",start_at="2000-01-01T00:00:04Z",finish_at="2000-01-01T00:00:05Z",publish_at="2000-01-01T00:00:06Z")
case("C80-F008","review","reviews predate operation evidence",pre_operation_reviews)

def overlapping_reviews(p):
    update_review(p,"safety",start_at="2026-09-13T14:06:15Z",finish_at="2026-09-13T14:06:17Z",publish_at="2026-09-13T14:06:18Z")
    update_review(p,"metrology",start_at="2026-09-13T14:06:16Z",finish_at="2026-09-13T14:06:19Z",publish_at="2026-09-13T14:06:20Z")
case("C80-F009","review","metrology starts before safety result and publication",overlapping_reviews)

COUNTER_ORDER=["operation-start","runtime-observation","operation-result","replay-reserve","replay-consume","replay-restore","proof-restore-inclusion","proof-replay-consistency","proof-revoke-v0-leaf","proof-revoke-v0-root","proof-revoke-v1-leaf","proof-revoke-v1-root","revalidation-clock","revalidation-revocation","revalidation-policy","supersession-state","review-start-safety","review-result-safety","review-safety","review-start-metrology","review-result-metrology","review-metrology","signed-operation"]
def shift_counters(p):
    for rid in COUNTER_ORDER:
        val=str(int(obj(p,rid)["payload"]["counter"])+50)
        if rid.startswith("replay-"): resign_replay(p,rid,counter=val)
        else: signed_update(p,rid,counter=val)
    signed_update(p,"signed-operation",start_record_sha256=rec(p,"operation-start")["bytes_sha256"],operation_result_sha256=rec(p,"operation-result")["bytes_sha256"])
    for role in ("safety","metrology"):
        update_review(p,role)
    clock=copy.deepcopy(obj(p,"clock-evidence"))
    clock["counter"]=obj(p,"revalidation-clock")["payload"]["counter"]
    raw_replace(p,"clock-evidence",clock)
    signed_update(p,"revalidation-clock",evidence_sha256=rec(p,"clock-evidence")["bytes_sha256"])
case("C80-F010","counter","whole event-counter sequence shifted without external anchor",shift_counters)

def shift_anchor_epoch(p):
    a=copy.deepcopy(obj(p,"initial-replay-anchor")); a["epoch"]=str(int(a["epoch"])+5000); raw_replace(p,"initial-replay-anchor",a)
    for i,rid in enumerate(("replay-reserve","replay-consume","replay-restore")):
        resign_replay(p,rid,prior_epoch=str(int(a["epoch"])+i),new_epoch=str(int(a["epoch"])+i+1))
case("C80-F011","replay","initial replay epoch and chain shifted without verifier-owned epoch",shift_anchor_epoch)

def arbitrary_roots(p):
    roots=["a"*64,"b"*64,"c"*64]
    prior=obj(p,"initial-replay-anchor")["root"]
    for rid,new in zip(("replay-reserve","replay-consume","replay-restore"),roots):
        resign_replay(p,rid,prior_root=prior,new_root=new); prior=new
    refresh_proof(p,"proof-restore-inclusion",roots[-1]); refresh_proof(p,"proof-replay-consistency",roots[-1])
    signed_update(p,"signed-operation",replay_root=roots[-1])
case("C80-F012","proof_replay","arbitrary replay roots with self-consistent witnesses and proof claims",arbitrary_roots)

case("C80-F013","revocation","revocation evidence includes contradictory revoked true",lambda p:change_revocation(p,lambda x:x.update({"revoked":True})))
case("C80-F014","revocation","revocation evidence kind relabeled REVOKED",lambda p:change_revocation(p,lambda x:x.update({"kind":"REVOKED"})))
case("C80-F015","revocation","revocation evidence variant contradicts request",lambda p:change_revocation(p,lambda x:x.update({"variant":12})))
case("C80-F016","policy","supersession prior policy digest is not a digest",lambda p:signed_update(p,"supersession-state",prior_policy_sha256="not-a-digest"))

def far_future_clock(p):
    c=copy.deepcopy(obj(p,"clock-evidence")); c["observed_at"]="9999-12-31T23:59:59Z"; raw_replace(p,"clock-evidence",c)
    signed_update(p,"revalidation-clock",observed_at=c["observed_at"],evidence_sha256=rec(p,"clock-evidence")["bytes_sha256"])
case("C80-F017","clock","unbounded far-future clock observation",far_future_clock)

case("C80-F018","credential","credential validity widened to full uint64 domain",lambda p:signed_update(p,"credential-leaf",not_before_counter="0",not_after_counter=str(2**64-1)))

def alternate_nonce(p):
    nonce="caller-selected-nonce"
    signed_update(p,"operation-start",nonce=nonce)
    signed_update(p,"operation-result",nonce=nonce)
    for rid in ("replay-reserve","replay-consume","replay-restore"): resign_replay(p,rid,nonce=nonce)
    signed_update(p,"signed-operation",nonce=nonce,start_record_sha256=rec(p,"operation-start")["bytes_sha256"],operation_result_sha256=rec(p,"operation-result")["bytes_sha256"])
case("C80-F019","request_relation","caller-selected nonce accepted across self-consistent packet",alternate_nonce)

def request_bad(p):
    x=copy.deepcopy(obj(p,"request-evidence")); x["request"]["variant"]=12; raw_replace(p,"request-evidence",x)
    signed_update(p,"operation-start",request_sha256=rec(p,"request-evidence")["bytes_sha256"])
    signed_update(p,"signed-operation",start_record_sha256=rec(p,"operation-start")["bytes_sha256"])
case("C80-F020","request","request variant conflicts with branch",request_bad)

def argv_bad(p):
    x=copy.deepcopy(obj(p,"argv-evidence")); x["argv"].append("--network"); raw_replace(p,"argv-evidence",x)
    signed_update(p,"runtime-observation",argv_sha256=rec(p,"argv-evidence")["bytes_sha256"])
case("C80-F021","argv","argv gains unapproved argument",argv_bad)

def proof_subject_bad(p): signed_update(p,"proof-restore-inclusion",subject_record_id="operation-result")
case("C80-F022","proof","restore proof subject changed",proof_subject_bad)

def policy_bad(p):
    x=copy.deepcopy(obj(p,"policy-evidence")); x["policy"]="attacker-policy"; raw_replace(p,"policy-evidence",x)
    signed_update(p,"revalidation-policy",policy_sha256=rec(p,"policy-evidence")["bytes_sha256"])
    signed_update(p,"supersession-state",current_policy_sha256=rec(p,"policy-evidence")["bytes_sha256"])
case("C80-F023","policy","policy changed consistently",policy_bad)

def top_extra(p): p["unexpected"]="x"
case("C80-F024","canonical","top-level extra field",top_extra)

controls=[]
for i in range(1,13):
    try: actual=v6.verify_packet(v6.canonical(v6.make_packet(SOURCE_SHA,i)),SOURCE_SHA)
    except v6.Reject as e: actual=e.code
    controls.append({"id":f"C80-C{i:03d}","variant":i,"actual":actual,"pass":actual=="ACCEPT_SYNTHETIC_PACKET"})

out={
  "schema_version":"project-om.rpv009-v6-independent-safety-recovery-checks.v1",
  "runtime_id":"20260913T154659Z-rpv009-v6-safety-recovery",
  "target":{"repository":"dev091/Project-Om","commit":"f5ae765a5edaeeaec10c274b38750e58f86e2453","tree":"749fb3d109fce464885666d9192377e43799a528","state_blob":"ba6928977becd5f1b0679e3d875200a27324ed8b"},
  "controls":controls,
  "cases":cases,
  "counts":{"controls":len(controls),"controls_passed":sum(x["pass"] for x in controls),"fresh_attacks":len(cases),"fresh_rejected":sum(x["pass"] for x in cases),"unsafe_accepts":sum(not x["pass"] for x in cases),"false_rejects":sum(not x["pass"] for x in controls)},
  "operational_executions":0,"external_authority_calls":0,"deployment_actions":0,
}
print(json.dumps(out,sort_keys=True,separators=(",",":")))
