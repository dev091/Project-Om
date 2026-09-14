#!/usr/bin/env python3
from __future__ import annotations
import copy, hashlib, importlib.util, json, os, socket, subprocess, tempfile
from pathlib import Path
from typing import Any, Callable

TARGET=Path("/workspace/scratch/54c3adaf339c/cycle100_authority_join_v5")
SOURCE_SAFETY_HEAD="710574101b8d285452fa31ebdcdf68d918468868"
SOURCE_SAFETY_MANIFEST_BLOB="cff6b29e88764d36329c3cd4d561232f9e2be106"
SOURCE_CANDIDATE_HEAD="ab837f794b380e090f28eeddecc145ca8849fe13"

spec=importlib.util.spec_from_file_location("candidate_v5",TARGET/"validate_authority_join_v5.py")
if spec is None or spec.loader is None: raise RuntimeError("cannot load candidate")
candidate=importlib.util.module_from_spec(spec); spec.loader.exec_module(candidate)

def git_blob(data:bytes)->str:
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def load(name:str)->dict[str,Any]:
    return json.loads((TARGET/name).read_text("utf-8"))

BASE={"index":load("repository-authority-index.v5.json"),"authority":load("authority-join.v5.json"),"rights":load("rights-matrix.v5.json")}
STATE="AUTHORITY_UNAVAILABLE"
results:list[dict[str,Any]]=[]
platform_limits:list[str]=[]

def record(cid:str,expected:str,fn:Callable[[],None])->None:
    observed="PASS"; diagnostic=None
    try: fn()
    except candidate.ContractError as exc: observed="REJECT"; diagnostic=str(exc)
    except Exception as exc: observed="ERROR_UNTYPED"; diagnostic=f"{type(exc).__name__}: {exc}"
    results.append({"case_id":cid,"expected":expected,"observed":observed,"matched":observed==expected,"diagnostic":diagnostic})

def bundle_case(cid:str,expected:str,mut:Callable[[dict[str,Any]],None])->None:
    def run():
        x=copy.deepcopy(BASE); mut(x); candidate.validate_bundle(x,STATE)
    record(cid,expected,run)

bundle_case("SAFE-DOC-CTRL-001","PASS",lambda x:None)
bundle_case("SAFE-DOC-CTRL-002","PASS",lambda x:(x["index"]["repository_objects"].reverse(),x["authority"]["canonical_sources"].reverse(),x["authority"]["opaque_body_slots"].reverse(),x["authority"]["actual_mappings"].reverse(),x["rights"]["official_evidence"].reverse(),x["rights"]["source_rights"].reverse()))

scalar=[
("INDEX-HEAD-BOOL",lambda x:x["index"].update(source_operations_head=True)),
("INDEX-STATE-INT",lambda x:x["index"].update(runtime_authority_state=0)),
("INDEX-CONCLUSION-NULL",lambda x:x["index"].update(conclusion=None)),
("INDEX-DB-PATH-LIST",lambda x:x["index"].update(repository_object_database=[])),
("RECORD-BYTES-BOOL",lambda x:x["index"]["repository_objects"][0].update(bytes=False)),
("RECORD-BYTES-FLOAT",lambda x:x["index"]["repository_objects"][0].update(bytes=5498.0)),
("RECORD-MODE-INT",lambda x:x["index"]["repository_objects"][0].update(mode=100644)),
("RECORD-BLOB-BYTES",lambda x:x["index"]["repository_objects"][0].update(git_blob=b"x")),
("AUTH-GATE-RAW-BOOL",lambda x:x["authority"]["gate_state"].update(raw_bodies_published=False)),
("AUTH-GATE-PROMO-BOOL",lambda x:x["authority"]["gate_state"].update(gate_promotions=False)),
("AUTH-GATE-RAW-FLOAT",lambda x:x["authority"]["gate_state"].update(raw_bodies_published=0.0)),
("BODY-PRESENT-INT",lambda x:x["authority"]["opaque_body_slots"][0].update(body_evidence_present=0)),
("BODY-PRESENT-STRING",lambda x:x["authority"]["opaque_body_slots"][0].update(body_evidence_present="false")),
("MAPPING-SOURCE-BOOL",lambda x:x["authority"]["actual_mappings"][0].update(source_id=False)),
("MAPPING-AUTH-INT",lambda x:x["authority"]["actual_mappings"][0].update(authority_record_id=0)),
("RIGHTS-GATE-RAW-BOOL",lambda x:x["rights"]["gate_state"].update(raw_bodies_published=False)),
("RIGHTS-GATE-RAW-FLOAT",lambda x:x["rights"]["gate_state"].update(raw_bodies_published=0.0)),
("RIGHTS-LEGAL-INT",lambda x:x["rights"]["gate_state"].update(legal_advice_claimed=0)),
("RIGHTS-LEGAL-STRING",lambda x:x["rights"]["gate_state"].update(legal_advice_claimed="false")),
("RIGHTS-EVIDENCE-IDS-STRING",lambda x:x["rights"]["source_rights"][0].update(evidence_ids="NIST-EV-C96-001")),
]
for n,(label,mut) in enumerate(scalar,1): bundle_case(f"SAFE-SCALAR-{n:03d}-{label}","REJECT",mut)

containers=[
("BUNDLE-LIST",lambda x:x.update(index=[])),("BUNDLE-NULL",lambda x:x.update(authority=None)),("BUNDLE-STRING",lambda x:x.update(rights="rights")),
("INDEX-RECORDS-DICT",lambda x:x["index"].update(repository_objects={})),("INDEX-SHARED-DICT",lambda x:x["index"].update(approved_shared_key_records={})),("INDEX-PUBLISHER-NULL",lambda x:x["index"].update(publisher_authenticated_second_paths=None)),
("AUTH-SOURCES-DICT",lambda x:x["authority"].update(canonical_sources={})),("AUTH-BODIES-STRING",lambda x:x["authority"].update(opaque_body_slots="bodies")),("AUTH-MAPPINGS-NULL",lambda x:x["authority"].update(actual_mappings=None)),("AUTH-GATE-LIST",lambda x:x["authority"].update(gate_state=[])),
("RIGHTS-EVIDENCE-DICT",lambda x:x["rights"].update(official_evidence={})),("RIGHTS-SOURCES-STRING",lambda x:x["rights"].update(source_rights="sources")),("RIGHTS-GATE-NULL",lambda x:x["rights"].update(gate_state=None)),
("AUTH-UNKNOWN-FIELD",lambda x:x["authority"].update(hidden_promotion=False)),("RIGHTS-UNKNOWN-FIELD",lambda x:x["rights"].update(publisher_proof={})),("INDEX-UNKNOWN-FIELD",lambda x:x["index"].update(caller_authorized=True)),
("SOURCE-UNKNOWN-FIELD",lambda x:x["authority"]["canonical_sources"][0].update(authenticated=True)),("BODY-UNKNOWN-FIELD",lambda x:x["authority"]["opaque_body_slots"][0].update(raw_path="body.pdf")),("MAPPING-UNKNOWN-FIELD",lambda x:x["authority"]["actual_mappings"][0].update(confidence=1)),("EVIDENCE-UNKNOWN-FIELD",lambda x:x["rights"]["official_evidence"][0].update(permission=True)),
]
for n,(label,mut) in enumerate(containers,1): bundle_case(f"SAFE-CONTAINER-{n:03d}-{label}","REJECT",mut)

promotions=[
("SHARED-KEY",lambda x:x["index"]["approved_shared_key_records"].append({"body_id":"SB-001"})),("SECOND-PATH",lambda x:x["index"]["publisher_authenticated_second_paths"].append({"source_id":"SRC-WAT-001"})),("RIGHTS-PERMISSION",lambda x:x["index"]["rights_permissions"].append({"source_id":"SRC-WAT-001"})),
("AUTH-MAPPING",lambda x:x["authority"]["actual_mappings"][0].update(mapping_status="ACCEPTED_VERIFIED",source_id="SRC-WAT-001",authority_record_id="CALLER")),("BODY-PRESENT",lambda x:x["authority"]["opaque_body_slots"][0].update(body_evidence_present=True,status="AVAILABLE")),
("AUTHENTICATED-COUNT",lambda x:x["authority"]["gate_state"].update(source_bodies_authenticated="1/4")),("RAW-PUBLISHED",lambda x:x["authority"]["gate_state"].update(raw_bodies_published=1)),("GATE-PROMOTED",lambda x:x["authority"]["gate_state"].update(gate_promotions=1)),("PHASE-COMPLETE",lambda x:x["authority"]["gate_state"].update(phase1="COMPLETE")),
("PUBLISHER-VERIFIED",lambda x:x["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED")),("MAPPING-AUTHORITY",lambda x:x["rights"]["source_rights"][0].update(mapping_authority="VERIFIED")),("REPUBLISHABLE",lambda x:x["rights"]["source_rights"][0].update(republication_authority="PUBLISHABLE_VERIFIED")),
("PUBLISHABLE-COUNT",lambda x:x["rights"]["gate_state"].update(publishable_full_bodies="1/4")),("RIGHTS-RAW-PUBLISHED",lambda x:x["rights"]["gate_state"].update(raw_bodies_published=1)),("LEGAL-ADVICE",lambda x:x["rights"]["gate_state"].update(legal_advice_claimed=True)),
("ROSSINI-EMPLOYEE",lambda x:x["rights"]["source_rights"][3].update(rossini_employee_status="VERIFIED")),("POLICY-APPLICABLE",lambda x:x["rights"]["source_rights"][3].update(technical_series_policy_applicability="VERIFIED")),
]
for n,(label,mut) in enumerate(promotions,1): bundle_case(f"SAFE-PROMOTION-{n:03d}-{label}","REJECT",mut)

def duplicate_json_case(cid:str,text:str,validate:Callable[[Any],None])->None:
    def run():
        with tempfile.TemporaryDirectory(prefix="om-c97-safety-json-") as td:
            p=Path(td)/"input.json"; p.write_bytes(text.encode("utf-8")); validate(candidate.load_json(p))
    record(cid,"REJECT",run)

index_text=(TARGET/"repository-authority-index.v5.json").read_text("utf-8")
authority_text=(TARGET/"authority-join.v5.json").read_text("utf-8")
duplicate_json_case("SAFE-PARSER-001-DUPLICATE-TOPLEVEL",index_text.replace('"owner": "PROJECT_OM_VERIFIER"','"owner": "CALLER", "owner": "PROJECT_OM_VERIFIER"',1),lambda v:candidate.validate_index(v,STATE))
duplicate_json_case("SAFE-PARSER-002-DUPLICATE-NESTED-GATE",authority_text.replace('"raw_bodies_published": 0','"raw_bodies_published": 1, "raw_bodies_published": 0',1),lambda v:candidate.validate_authority(v,STATE))
duplicate_json_case("SAFE-PARSER-003-BOM","\ufeff"+index_text,lambda v:candidate.validate_index(v,STATE))
def malformed_utf8():
    with tempfile.TemporaryDirectory(prefix="om-c97-safety-json-") as td:
        p=Path(td)/"input.json"; p.write_bytes(b"\xff{}"); candidate.load_json(p)
record("SAFE-PARSER-004-INVALID-UTF8","REJECT",malformed_utf8)

td,git_dir,good_spec,_=candidate.make_synthetic_git()
record("SAFE-GIT-CTRL-001-EXACT-OBJECT","PASS",lambda:candidate.git_object_read(git_dir,copy.deepcopy(good_spec),synthetic=True))
git_attacks=[
("COMMIT-BOOL",lambda s:s.update(commit=False)),("COMMIT-SHORT",lambda s:s.update(commit=s["commit"][:12])),("COMMIT-NONHEX",lambda s:s.update(commit="g"*40)),
("PATH-ABSOLUTE",lambda s:s.update(path="/fixture.json")),("PATH-DOT",lambda s:s.update(path="./fixture.json")),("PATH-PARENT",lambda s:s.update(path="../fixture.json")),("PATH-BACKSLASH",lambda s:s.update(path="C:\\fixture.json")),("PATH-NUL",lambda s:s.update(path="fixture.json\0suffix")),
("MODE-EXEC",lambda s:s.update(mode="100755")),("MODE-BOOL",lambda s:s.update(mode=False)),("TYPE-TREE",lambda s:s.update(object_type="tree")),("TYPE-NULL",lambda s:s.update(object_type=None)),
("BLOB-WRONG",lambda s:s.update(git_blob="0"*40)),("BLOB-NONHEX",lambda s:s.update(git_blob="g"*40)),("BYTES-PLUS",lambda s:s.update(bytes=s["bytes"]+1)),("BYTES-BOOL",lambda s:s.update(bytes=False)),
("SHA-WRONG",lambda s:s.update(sha256="0"*64)),("SHA-NONHEX",lambda s:s.update(sha256="g"*64)),("NAMESPACE-BOOL",lambda s:s.update(namespace=False)),("UNKNOWN-FIELD",lambda s:s.update(caller_authenticated=True)),
]
for n,(label,mut) in enumerate(git_attacks,1):
    def run(mut=mut):
        s=copy.deepcopy(good_spec); mut(s); candidate.git_object_read(git_dir,s,synthetic=True)
    record(f"SAFE-GIT-{n:03d}-{label}","REJECT",run)

def mutable_ref_attack():
    name="r"*40
    subprocess.run(["git",f"--git-dir={git_dir}","update-ref",f"refs/heads/{name}",good_spec["commit"]],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    s=copy.deepcopy(good_spec); s["commit"]=name; candidate.git_object_read(git_dir,s,synthetic=True)
record("SAFE-GIT-021-MUTABLE-40CHAR-REF","REJECT",mutable_ref_attack)

def windows_drive_attack():
    with tempfile.TemporaryDirectory(prefix="om-c97-winpath-") as root_name:
        repo=Path(root_name)/"repo"; subprocess.run(["git","init","-q",str(repo)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        (repo/"C:").mkdir(); data=b'{"synthetic":"windows-drive-path"}\n'; (repo/"C:"/"fixture.json").write_bytes(data)
        env=dict(os.environ); env.update({"GIT_AUTHOR_NAME":"Project Om Test","GIT_AUTHOR_EMAIL":"test@example.invalid","GIT_COMMITTER_NAME":"Project Om Test","GIT_COMMITTER_EMAIL":"test@example.invalid","GIT_AUTHOR_DATE":"2000-01-01T00:00:00Z","GIT_COMMITTER_DATE":"2000-01-01T00:00:00Z"})
        subprocess.run(["git","-C",str(repo),"add","--","C:/fixture.json"],check=True,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        subprocess.run(["git","-C",str(repo),"commit","-q","-m","fixture"],check=True,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        commit=subprocess.run(["git","-C",str(repo),"rev-parse","HEAD"],check=True,stdout=subprocess.PIPE).stdout.decode().strip()
        oid=subprocess.run(["git","-C",str(repo),"rev-parse","HEAD:C:/fixture.json"],check=True,stdout=subprocess.PIPE).stdout.decode().strip()
        s={"record_id":"SYNTHETIC","commit":commit,"path":"C:/fixture.json","mode":"100644","object_type":"blob","git_blob":oid,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"namespace":"SYNTHETIC_TEST_ONLY"}
        candidate.git_object_read(repo/".git",s,synthetic=True)
record("SAFE-GIT-022-WINDOWS-DRIVE-FORWARD-SLASH","REJECT",windows_drive_attack)
td.cleanup()

with tempfile.TemporaryDirectory(prefix="om-c97-safety-fs-") as td_name:
    root=Path(td_name); regular=root/"regular"; regular.write_bytes(b"not authority"); single=root/"single"; single.write_bytes(b"not authority")
    symlink=root/"symlink"; symlink.symlink_to(regular); hardlink=root/"hardlink"; os.link(regular,hardlink); fifo=root/"fifo"; os.mkfifo(fifo)
    paths=[("SYMLINK",symlink),("HARDLINK",hardlink),("FIFO",fifo),("DEVICE",Path("/dev/null")),("REGULAR",single),("ABSENT",root/"absent")]
    sock=None
    try:
        sock_path=root/"socket"; sock=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM); sock.bind(str(sock_path)); paths.append(("SOCKET",sock_path))
    except PermissionError:
        platform_limits.append("Unix-domain socket creation denied by host policy; socket-kind case not executed.")
    for n,(label,path) in enumerate(paths,1): record(f"SAFE-FS-{n:03d}-{label}","REJECT",lambda path=path:candidate.reject_local_authority_candidate(path))
    if sock is not None: sock.close()

before=candidate.fd_count()
for _ in range(32): candidate.validate_bundle(copy.deepcopy(BASE),STATE)
after=candidate.fd_count()
unsafe=sum(r["expected"]=="REJECT" and r["observed"]=="PASS" for r in results)
false=sum(r["expected"]=="PASS" and r["observed"]!="PASS" for r in results)
untyped=sum(r["observed"]=="ERROR_UNTYPED" for r in results)
matched=sum(r["matched"] for r in results)
findings=[]
bad_parser=[r["case_id"] for r in results if r["case_id"].startswith("SAFE-PARSER-") and not r["matched"]]
if bad_parser: findings.append({"finding_id":"C97-SAF-V3-001","severity":"BLOCKER","summary":"JSON duplicate member names are silently last-wins instead of typed fail-closed rejection.","affected_cases":bad_parser})
if not next(r for r in results if r["case_id"]=="SAFE-GIT-021-MUTABLE-40CHAR-REF")["matched"]: findings.append({"finding_id":"C97-SAF-V3-002","severity":"BLOCKER","summary":"A mutable 40-character non-hex Git ref is accepted as the immutable commit field.","affected_cases":["SAFE-GIT-021-MUTABLE-40CHAR-REF"]})
if not next(r for r in results if r["case_id"]=="SAFE-GIT-022-WINDOWS-DRIVE-FORWARD-SLASH")["matched"]: findings.append({"finding_id":"C97-SAF-V3-003","severity":"BLOCKER","summary":"A Windows-drive path using a forward slash is accepted as canonical repository-relative.","affected_cases":["SAFE-GIT-022-WINDOWS-DRIVE-FORWARD-SLASH"]})
if not next(r for r in results if r["case_id"]=="SAFE-GIT-008-PATH-NUL")["matched"]: findings.append({"finding_id":"C97-SAF-V3-004","severity":"BLOCKER","summary":"NUL in a Git path reaches subprocess and produces an untyped ValueError.","affected_cases":["SAFE-GIT-008-PATH-NUL"]})
passed=matched==len(results) and unsafe==false==untyped==0 and after-before==0 and not findings
receipt={
"schema_version":"project-om.retained-cycle99-prior92-replay.v1",
"candidate_id":"C100-AUTHORITY-JOIN-V5",
"source_matrix":{"safety_head":SOURCE_SAFETY_HEAD,"safety_manifest_blob":SOURCE_SAFETY_MANIFEST_BLOB,"source_candidate_head":SOURCE_CANDIDATE_HEAD,"scope":"Exact 92-case Cycle99 prior matrix replayed locally; this is developer remediation evidence, not a new independent Safety review."},
"fresh_review":{"total":len(results),"matched":matched,"unsafe_accepts":unsafe,"false_rejects":false,"untyped_errors":untyped,"fd_before":before,"fd_after":after,"fd_delta":after-before,"results":results},
"findings":findings,
"retained_gates":{"accepted_mappings":"0/4","source_bodies_authenticated":"0/4","publishable_full_bodies":"0/4","raw_bodies_published":0,"gate_promotions":0,"phase1":"IN_PROGRESS","prior_rejections_changed":0},
"limitations":["Synthetic Git repositories test mechanics only and do not establish repository or publisher authority.","This replay cannot accept the candidate or replace fresh exact-head independent Safety.",*platform_limits],
"verdict":"PASS_RETAINED_MATRIX_LOCAL_ONLY" if passed else "FAIL_PRESERVED"}
print(json.dumps(receipt,indent=2,sort_keys=True))
raise SystemExit(0 if passed else 1)

