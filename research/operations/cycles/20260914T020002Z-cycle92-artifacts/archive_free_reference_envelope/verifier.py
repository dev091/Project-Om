#!/usr/bin/env python3
import argparse, copy, hashlib, json, os, pathlib, re, sys
EXPECTED_ROOT='1ed4a3c26444c57958dafaca02628940666cef5455e88edf3086dcc89d7ac33d'
EXPECTED_IDS_ROOT='6a442025c1df76d8f704032a12cf3be8785a63dd2ebd28b386ca4bf0d977d3ed'
EXPECTED_COUNT=56
ENTRY_KEYS={"evidence_id","group","commit","path","mode","git_blob","bytes","sha256"}
TOP_KEYS={"schema_version","repository","scope","decision","entry_count","entries","inventory_root_sha256","required_evidence_ids_sha256","ordering_contract","caller_order_authoritative","excluded_archives","source_bodies","prior_failures","retained_gates","limitations"}
EXCLUDED={"source-safety.tar.gz","source-v13.tar.gz"}
GROUPS={"v14_candidate_text":17,"cycle91_safety_reject":16,"cycle91_authentication_failure":11,"cycle92_missing_objects_failure":12}
class VerificationError(Exception):
    def __init__(self, code, detail=""): super().__init__(detail); self.code=code; self.detail=detail
def canon(o): return json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def digest(o): return hashlib.sha256(canon(o)).hexdigest()
def no_dupes(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise VerificationError("E_DUPLICATE_KEY",k)
        d[k]=v
    return d
def load_strict(path):
    try: raw=pathlib.Path(path).read_bytes(); text=raw.decode("utf-8")
    except UnicodeDecodeError as e: raise VerificationError("E_UTF8",str(e))
    try: return json.loads(text,object_pairs_hook=no_dupes,parse_constant=lambda x: (_ for _ in ()).throw(VerificationError("E_NONFINITE",x)))
    except VerificationError: raise
    except Exception as e: raise VerificationError("E_JSON",str(e))
def valid_path(p):
    if type(p) is not str or not p or "\\" in p or ":" in p or p.startswith("/"): return False
    parts=p.split("/")
    return all(x not in ("",".","..") for x in parts) and not re.match(r"^[A-Za-z]:",p)
def verify(env, observed):
    if type(env) is not dict or set(env)!=TOP_KEYS: raise VerificationError("E_SCHEMA","top")
    if env["schema_version"]!="project-om.archive-free-reference-envelope.v1" or env["repository"]!="dev091/Project-Om": raise VerificationError("E_SCHEMA","identity")
    if env["decision"]!="PASS_BOUNDED_REFERENCE_ENVELOPE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY": raise VerificationError("E_LIFECYCLE","decision")
    if env["ordering_contract"]!="INTERNAL_SORT_BY_EVIDENCE_ID_UTF8" or env["caller_order_authoritative"] is not False: raise VerificationError("E_ORDER","metadata")
    es=env["entries"]
    if type(es) is not list or env["entry_count"]!=EXPECTED_COUNT or len(es)!=EXPECTED_COUNT: raise VerificationError("E_COUNT","entries")
    seen=set(); folded=set(); groups={}
    for e in es:
        if type(e) is not dict or set(e)!=ENTRY_KEYS: raise VerificationError("E_ENTRY_SCHEMA","")
        if not all(type(e[x]) is str for x in ("evidence_id","group","commit","path","mode","git_blob","sha256")) or type(e["bytes"]) is not int or isinstance(e["bytes"],bool): raise VerificationError("E_TYPE",e.get("evidence_id",""))
        if e["bytes"]<=0 or e["mode"]!="100644" or not re.fullmatch(r"[0-9a-f]{40}",e["commit"]) or not re.fullmatch(r"[0-9a-f]{40}",e["git_blob"]) or not re.fullmatch(r"[0-9a-f]{64}",e["sha256"]): raise VerificationError("E_IDENTITY",e["evidence_id"])
        if not valid_path(e["path"]): raise VerificationError("E_PATH",e["evidence_id"])
        if e["path"].split("/")[-1] in EXCLUDED or e["path"].endswith(".tar.gz"): raise VerificationError("E_ARCHIVE",e["evidence_id"])
        key=e["evidence_id"]
        if key in seen or key.casefold() in folded: raise VerificationError("E_DUPLICATE",key)
        seen.add(key); folded.add(key.casefold()); groups[e["group"]]=groups.get(e["group"],0)+1
    ordered=sorted(es,key=lambda e:e["evidence_id"].encode())
    if digest(ordered)!=EXPECTED_ROOT or env["inventory_root_sha256"]!=EXPECTED_ROOT: raise VerificationError("E_ROOT","inventory")
    if digest([e["evidence_id"] for e in ordered])!=EXPECTED_IDS_ROOT or env["required_evidence_ids_sha256"]!=EXPECTED_IDS_ROOT: raise VerificationError("E_REQUIRED_SET","ids")
    if groups!=GROUPS: raise VerificationError("E_GROUPS",str(groups))
    xa=env["excluded_archives"]
    if type(xa) is not list or {x.get("relative_name") for x in xa}!=EXCLUDED or any(x.get("git_object_status")!="NOT_FOUND_404" for x in xa): raise VerificationError("E_ARCHIVE_EXCLUSION","")
    sb=env["source_bodies"]
    if type(sb) is not list or len(sb)!=4 or any(x.get("status")!="UNAVAILABLE_UNVERIFIED" or x.get("body_evidence_present") is not False for x in sb): raise VerificationError("E_SOURCE_BODY","")
    pf=env["prior_failures"]
    if type(pf) is not list or len(pf)!=4 or any("PASS" in x.get("status","") for x in pf): raise VerificationError("E_FAILURE_HISTORY","")
    if type(observed) is dict and observed.get("schema_version")=="project-om.archive-free-source-authentication.v1":
        observed=observed.get("referenced_text_objects",{}).get("observed")
    if type(observed) is not list: raise VerificationError("E_OBSERVED_TYPE","")
    em={(e["commit"],e["path"]):e for e in es}; om={(e.get("commit"),e.get("path")):e for e in observed if type(e) is dict}
    if set(em)!=set(om): raise VerificationError("E_CLOSED_INVENTORY","")
    for k,e in em.items():
        o=om[k]
        for f in ("mode","git_blob","bytes","sha256"):
            if o.get(f)!=e[f]: raise VerificationError("E_OBSERVED_IDENTITY",e["evidence_id"]+":"+f)
    return {"code":"PASS_VALID","entries":len(es),"inventory_root_sha256":EXPECTED_ROOT}
def main():
    ap=argparse.ArgumentParser();ap.add_argument("envelope");ap.add_argument("observed");a=ap.parse_args()
    try: out=verify(load_strict(a.envelope),load_strict(a.observed)); print(json.dumps(out,sort_keys=True,separators=(",",":"))); return 0
    except VerificationError as e: print(json.dumps({"code":e.code,"detail":e.detail},sort_keys=True,separators=(",",":"))); return 1
if __name__=="__main__": raise SystemExit(main())
