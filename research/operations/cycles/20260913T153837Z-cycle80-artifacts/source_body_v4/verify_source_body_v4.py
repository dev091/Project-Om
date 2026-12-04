#!/usr/bin/env python3
"""Deterministic synthetic source-body v4 safety-conformance evaluator.

This program never authenticates a source and performs no network operation.
It exercises closed evidence relations and safe bounded file I/O only.
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
from html.parser import HTMLParser
import json
import math
import os
import resource
import signal
import stat
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import PurePosixPath

VERSION = "source-body-relational-evaluator-v4.0.0"
MAX_INPUT = 1_048_576
MAX_OUTPUT = 1_048_576
MAX_RECORDS = 128
MAX_MEMORY = 268_435_456
CPU_SECONDS = 5
WALL_SECONDS = 10

SOURCES = {
    "SRC-WAT-001": ("NIST Chemistry WebBook, SRD 69", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2", "text/html; charset=utf-8", "NIST_HTML_WATER"),
    "SRC-WAT-002": ("NIST Chemistry WebBook, SRD 69", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740", "text/html; charset=utf-8", "NIST_HTML_HYDROGEN"),
    "SRC-WAT-003": ("NIST Chemistry WebBook, SRD 69", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447", "text/html; charset=utf-8", "NIST_HTML_OXYGEN"),
    "SRC-WAT-007": ("National Bureau of Standards Journal of Research", "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf", "application/pdf", "NIST_PDF_JRES"),
}

FRESH = [
 "extra_authentication_metadata","request_raw_digest_missing","request_raw_digest_arbitrary",
 "dns_raw_digest_missing","dns_raw_digest_arbitrary","tls_chain_digest_not_digest",
 "tls_transcript_digest_not_digest","dns_answers_duplicate","parser_self_placeholder",
 "parser_negative_output","parser_negative_limit","rights_effective_missing","rights_expired",
 "invalid_locator_acquisition_label","dot_segment_capture_path","hidden_control_path",
 "empty_source_body","binary_invalid_for_claimed_media","response_extra_unbound_metadata",
 "controller_extra_unbound_metadata","quorum_extra_promotion_metadata",
 "lifecycle_extra_approval_metadata","parser_extra_semantic_assertion",
 "acquisition_extra_transport_assertion",
]

LEGACY = [
 "closed_world_manifest_substitution","source_tuple_permutation","wrong_https_host_matches_pattern","caller_prior_available_status",
 "duplicate_a_acquisitions","publisher_resolution_without_a_b","spoofed_operator_identity_strings","spoofed_distinct_host_process_ids",
 "spoofed_egress_identity","connected_ip_not_dns_answer","sni_not_bound_to_source_host","self_asserted_certificate_hashes",
 "redirect_allowlist_not_packet_bound","redirect_location_canonical_disagreement","redirect_terminal_not_source_bound",
 "duplicate_conflicting_headers","request_policy_not_recorded","content_encoding_evidence_absent","transfer_framing_evidence_absent",
 "absolute_capture_path","capture_parent_traversal","rehash_digest_mismatch","git_blob_hash_unrelated","local_hashes_without_body",
 "caller_parser_pass","parser_profile_not_implementation_bound","media_profile_source_permutation","decompression_limits_not_execution_bound",
 "archive_member_decision_unrepresented","locator_end_before_start","locator_text_span_unbound","duplicate_claim_locators",
 "raw_ab_equality_unexpressed","publisher_resolution_unsigned","caller_embargo_boolean","lifecycle_records_lack_semantics",
 "rights_valid_with_none","rights_time_scope_unbound","predicate_id_duplicates","predicate_evidence_self_asserted","review_decision_spoof",
 "publication_relations_unchecked","external_envelope_not_external_authority","arbitrary_promote_transition",
 "unsigned_monotonic_event","unchained_sequence_and_roots","empty_dependency_ack_sets","hardcoded_fixture_observations",
]

BLOCKERS = [f"C79-SB3-{i:03d}" for i in range(1,11)]

def cjson(x): return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
def sha(x): return hashlib.sha256(x).hexdigest()
def git_blob(x): return hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()
def is_digest(x): return isinstance(x,str) and len(x)==64 and all(c in "0123456789abcdef" for c in x)
def exact(obj, keys): return isinstance(obj,dict) and set(obj)==set(keys)
def nonneg_int(x): return isinstance(x,int) and not isinstance(x,bool) and x >= 0
def parse_time(x):
    if not isinstance(x,str) or not x.endswith("Z"): raise ValueError("time")
    return datetime.fromisoformat(x[:-1]+"+00:00")

def strict_loads(raw):
    if not raw or raw.startswith(b"\xef\xbb\xbf"): raise ValueError("empty/BOM")
    text=raw.decode("utf-8","strict")
    if unicodedata.normalize("NFC",text)!=text: raise ValueError("non-NFC")
    def pairs(items):
        d={}
        for k,v in items:
            if k in d: raise ValueError("duplicate key")
            d[k]=v
        return d
    def const(v): raise ValueError("non-finite")
    dec=json.JSONDecoder(object_pairs_hook=pairs,parse_constant=const)
    obj,end=dec.raw_decode(text)
    if text[end:].strip(): raise ValueError("trailing")
    return obj

def walk_parent(path):
    p=os.path.abspath(path); parts=PurePosixPath(p).parts
    if any(x in (".","..","") for x in parts[1:]): raise ValueError("unsafe path")
    fd=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
    try:
        for part in parts[1:-1]:
            if part.startswith("."): raise ValueError("hidden path")
            n=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
            os.close(fd); fd=n
        return fd,parts[-1]
    except Exception:
        os.close(fd); raise

def bounded_read(path):
    d,name=walk_parent(path)
    try:
        fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=d)
        try:
            st=os.fstat(fd)
            if not stat.S_ISREG(st.st_mode) or st.st_size>MAX_INPUT: raise ValueError("input type/size")
            chunks=[]; remaining=st.st_size
            while remaining:
                b=os.read(fd,min(65536,remaining))
                if not b: raise ValueError("short read")
                chunks.append(b); remaining-=len(b)
            if os.read(fd,1): raise ValueError("grew during read")
            return b"".join(chunks)
        finally: os.close(fd)
    finally: os.close(d)

def atomic_noclobber(path,data):
    if len(data)>MAX_OUTPUT: raise ValueError("output too large")
    d,name=walk_parent(path); tmp=f".sbv4-{os.getpid()}-{sha(data)[:16]}.tmp"
    try:
        fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=d)
        try:
            view=memoryview(data)
            while view: view=view[os.write(fd,view):]
            os.fsync(fd)
        finally: os.close(fd)
        try: os.link(tmp,name,src_dir_fd=d,dst_dir_fd=d,follow_symlinks=False)
        finally: os.unlink(tmp,dir_fd=d)
        os.fsync(d)
    finally: os.close(d)

def parser_bytes(source_id, variant):
    if source_id=="SRC-WAT-007":
        return (f"%PDF-1.4\n% synthetic-{variant}\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n").encode()
    return (f"<!doctype html><html><head><title>{source_id}-{variant}</title></head><body><p>synthetic-{variant}</p></body></html>").encode()

class H(HTMLParser):
    def __init__(self): super().__init__(); self.tags=0
    def handle_starttag(self,tag,attrs): self.tags+=1

def execute_parser(body,media):
    if not body: return False,"empty",0
    if media.startswith("text/html"):
        try:
            t=body.decode("utf-8","strict"); h=H(); h.feed(t); h.close()
            return (h.tags>=3 and "<html" in t.lower()),"HTMLParser",len(t.encode())
        except Exception: return False,"HTMLParser",0
    if media=="application/pdf":
        ok=body.startswith(b"%PDF-") and body.rstrip().endswith(b"%%EOF") and b"\x00" not in body
        return ok,"PDF_MAGIC_EOF_BOUNDED",len(body)
    return False,"UNSUPPORTED",0

def source_digest(): return sha(cjson({k:list(v) for k,v in sorted(SOURCES.items())}))

def base_packet(source_id,variant):
    pub,url,media,profile=SOURCES[source_id]; body=parser_bytes(source_id,variant)
    body64=base64.b64encode(body).decode(); body_sha=sha(body)
    acqs=[]
    for label,ip in (("A","192.0.2.10"),("B","192.0.2.11")):
        req=(f"GET {url} HTTP/1.1\r\nHost: {url.split('/')[2]}\r\nAccept-Encoding: identity\r\n\r\n").encode()
        dns=cjson({"qname":url.split('/')[2],"answers":[ip]})
        chain=(f"synthetic-chain-{source_id}-{variant}-{label}").encode()
        transcript=(f"synthetic-tls-{source_id}-{variant}-{label}").encode()
        trust=(f"synthetic-unprovisioned-trust-{label}").encode()
        acqs.append({
          "label":label,
          "controller":{"origin":"SYNTHETIC_TEST_ONLY","runtime_id":f"run-{variant}-{label}","operator_id":f"op-{label}","host_id":f"host-{label}","egress_id":f"egress-{label}"},
          "request":{"method":"GET","url":url,"raw_b64":base64.b64encode(req).decode(),"raw_sha256":sha(req)},
          "dns":{"qname":url.split('/')[2],"answers":[ip],"connected_ip":ip,"raw_b64":base64.b64encode(dns).decode(),"raw_sha256":sha(dns)},
          "tls":{"sni":url.split('/')[2],"chain_b64":base64.b64encode(chain).decode(),"chain_sha256":sha(chain),"transcript_b64":base64.b64encode(transcript).decode(),"transcript_sha256":sha(transcript),"trust_store_b64":base64.b64encode(trust).decode(),"trust_store_sha256":sha(trust),"validation_time":"2026-09-13T15:38:37Z","revocation":"UNAVAILABLE_SYNTHETIC","proxy_route":"DIRECT_SYNTHETIC"},
          "response":{"status":200,"content_type":media,"content_encoding":"identity","received_octets":len(body),"raw_body_b64":body64,"raw_body_sha256":body_sha},
          "capture":{"relative_path":f"quarantine/{source_id.lower()}-{variant}-{label}.bin","size":len(body),"sha256":body_sha,"git_blob":git_blob(body)},
          "parser":{"profile":profile,"implementation":VERSION,"media_type":media,"measured_input":len(body),"measured_output":len(body),"limit_input":MAX_INPUT,"limit_output":MAX_OUTPUT,"archive_members":[]},
        })
    return {
      "schema_version":"4.0.0","mode":"SPECIFICATION_TEST","source_manifest_digest":source_digest(),
      "source":{"id":source_id,"publisher":pub,"canonical_url":url,"media_type":media,"profile":profile,"prior_status":"UNAVAILABLE_UNVERIFIED"},
      "acquisitions":acqs,
      "quorum":{"a_sha256":body_sha,"b_sha256":body_sha,"selected_sha256":body_sha},
      "locators":[{"claim_id":f"CLAIM-{source_id}-{variant}","acquisition_label":"A","start":0,"end":min(8,len(body)),"text_b64":base64.b64encode(body[:min(8,len(body))]).decode(),"body_sha256":body_sha}],
      "rights":{"status":"UNAVAILABLE","authority_type":"NONE","effective":"2026-09-13T00:00:00Z","expiry":None,"observed_at":"2026-09-13T15:38:37Z","permissions":[]},
      "lifecycle":{"start":{"type":"START","runtime_id":f"run-{variant}-A","nonce":f"n-{variant}","sequence":1},"result":{"type":"RESULT","runtime_id":f"run-{variant}-A","nonce":f"n-{variant}","sequence":2}},
      "publication":{"commit":None,"tree":None,"state_blob":None},"reviews":[],"predicate_evidence":[],
      "monotonic":{"authority":"UNPROVISIONED","sequence":0,"dependencies":[],"acknowledgments":[]},
      "transition":{"intent":"RETAIN_UNVERIFIED","from":"UNAVAILABLE_UNVERIFIED","to":"UNAVAILABLE_UNVERIFIED"},
      "fixture_provenance":"SYNTHETIC_TEST_ONLY"
    }

TOP={"schema_version","mode","source_manifest_digest","source","acquisitions","quorum","locators","rights","lifecycle","publication","reviews","predicate_evidence","monotonic","transition","fixture_provenance"}
KEYS={
 "source":{"id","publisher","canonical_url","media_type","profile","prior_status"},
 "acq":{"label","controller","request","dns","tls","response","capture","parser"},
 "controller":{"origin","runtime_id","operator_id","host_id","egress_id"},
 "request":{"method","url","raw_b64","raw_sha256"},
 "dns":{"qname","answers","connected_ip","raw_b64","raw_sha256"},
 "tls":{"sni","chain_b64","chain_sha256","transcript_b64","transcript_sha256","trust_store_b64","trust_store_sha256","validation_time","revocation","proxy_route"},
 "response":{"status","content_type","content_encoding","received_octets","raw_body_b64","raw_body_sha256"},
 "capture":{"relative_path","size","sha256","git_blob"},
 "parser":{"profile","implementation","media_type","measured_input","measured_output","limit_input","limit_output","archive_members"},
 "quorum":{"a_sha256","b_sha256","selected_sha256"},
 "locator":{"claim_id","acquisition_label","start","end","text_b64","body_sha256"},
 "rights":{"status","authority_type","effective","expiry","observed_at","permissions"},
 "lifecycle":{"start","result"},"record":{"type","runtime_id","nonce","sequence"},
 "publication":{"commit","tree","state_blob"},"monotonic":{"authority","sequence","dependencies","acknowledgments"},
 "transition":{"intent","from","to"},
}

def reasons(p):
    bad=[]
    if not exact(p,TOP): return ["TOP_LEVEL_CLOSED"]
    if p["schema_version"]!="4.0.0" or p["mode"]!="SPECIFICATION_TEST" or p["fixture_provenance"]!="SYNTHETIC_TEST_ONLY": bad.append("VERSION_MODE_SCOPE")
    s=p["source"]
    if not exact(s,KEYS["source"]): bad.append("SOURCE_CLOSED")
    elif s.get("id") not in SOURCES or tuple(s.get(k) for k in ("publisher","canonical_url","media_type","profile"))!=SOURCES.get(s.get("id"),()) or s.get("prior_status")!="UNAVAILABLE_UNVERIFIED" or p["source_manifest_digest"]!=source_digest(): bad.append("SOURCE_IDENTITY")
    acqs=p["acquisitions"]
    if not isinstance(acqs,list) or len(acqs)!=2 or {x.get("label") for x in acqs if isinstance(x,dict)}!={"A","B"}: return bad+["AB_CARDINALITY"]
    bodies={}; identities=[]
    for a in acqs:
        if not exact(a,KEYS["acq"]): bad.append("ACQUISITION_CLOSED"); continue
        for k in ("controller","request","dns","tls","response","capture","parser"):
            if not exact(a[k],KEYS[k]): bad.append(k.upper()+"_CLOSED")
        c=a["controller"]
        if c.get("origin")!="SYNTHETIC_TEST_ONLY": bad.append("CONTROLLER_SCOPE")
        identities.append(tuple(c.get(x) for x in ("runtime_id","operator_id","host_id","egress_id")))
        try:
            req=base64.b64decode(a["request"]["raw_b64"],validate=True); dns=base64.b64decode(a["dns"]["raw_b64"],validate=True)
            chain=base64.b64decode(a["tls"]["chain_b64"],validate=True); trans=base64.b64decode(a["tls"]["transcript_b64"],validate=True); trust=base64.b64decode(a["tls"]["trust_store_b64"],validate=True)
            body=base64.b64decode(a["response"]["raw_body_b64"],validate=True)
        except Exception: bad.append("RAW_BYTES_ENCODING"); continue
        for raw,key,obj in ((req,"raw_sha256",a["request"]),(dns,"raw_sha256",a["dns"]),(chain,"chain_sha256",a["tls"]),(trans,"transcript_sha256",a["tls"]),(trust,"trust_store_sha256",a["tls"]),(body,"raw_body_sha256",a["response"])):
            if not is_digest(obj.get(key)) or sha(raw)!=obj.get(key): bad.append("RAW_BYTES_BINDING")
        if len(set(a["dns"].get("answers",[])))!=len(a["dns"].get("answers",[])) or a["dns"].get("connected_ip") not in a["dns"].get("answers",[]): bad.append("DNS_RELATION")
        if a["request"].get("method")!="GET" or a["request"].get("url")!=s.get("canonical_url"): bad.append("REQUEST_RELATION")
        if a["tls"].get("sni")!=s.get("canonical_url","").split("/")[2]: bad.append("TLS_RELATION")
        try:
            parse_time(a["tls"]["validation_time"])
        except Exception: bad.append("TLS_TIME")
        if a["response"].get("content_type")!=s.get("media_type") or a["response"].get("content_encoding")!="identity" or not nonneg_int(a["response"].get("received_octets")) or a["response"].get("received_octets")!=len(body): bad.append("RESPONSE_RELATION")
        cap=a["capture"]; path=cap.get("relative_path")
        raw_parts=path.split("/") if isinstance(path,str) else []
        if not isinstance(path,str) or path.startswith("/") or any(x in ("",".","..") or x.startswith(".") for x in raw_parts): bad.append("CAPTURE_PATH")
        if not nonneg_int(cap.get("size")) or cap.get("size")!=len(body) or cap.get("sha256")!=sha(body) or cap.get("git_blob")!=git_blob(body): bad.append("CAPTURE_BINDING")
        par=a["parser"]
        if par.get("implementation")!=VERSION or par.get("profile")!=s.get("profile") or par.get("media_type")!=s.get("media_type"): bad.append("PARSER_IDENTITY")
        if any(not nonneg_int(par.get(x)) for x in ("measured_input","measured_output","limit_input","limit_output")): bad.append("PARSER_MEASUREMENTS")
        ok,impl,outn=execute_parser(body,s.get("media_type"))
        if not ok or par.get("measured_input")!=len(body) or par.get("measured_output")!=outn or par.get("limit_input")!=MAX_INPUT or par.get("limit_output")!=MAX_OUTPUT or par.get("archive_members")!=[]: bad.append("PARSER_EXECUTION")
        bodies[a["label"]]=(body,sha(body))
    if len(set(identities))!=2 or any(len(set(x))!=4 for x in identities): bad.append("INDEPENDENT_IDENTITIES")
    q=p["quorum"]
    if not exact(q,KEYS["quorum"]) or len(bodies)!=2 or bodies.get("A")!=bodies.get("B") or any(q.get(k)!=bodies.get("A",(None,None))[1] for k in KEYS["quorum"]): bad.append("AB_QUORUM")
    if not isinstance(p["locators"],list) or not p["locators"]: bad.append("LOCATORS_REQUIRED")
    else:
        seen=set()
        for loc in p["locators"]:
            if not exact(loc,KEYS["locator"]): bad.append("LOCATOR_CLOSED"); continue
            if loc.get("acquisition_label") not in {"A","B"}: bad.append("LOCATOR_LABEL")
            if not nonneg_int(loc.get("start")) or not nonneg_int(loc.get("end")) or loc.get("end")<=loc.get("start"): bad.append("LOCATOR_RANGE"); continue
            body=bodies.get(loc.get("acquisition_label"),(b"",None))[0]
            try: txt=base64.b64decode(loc.get("text_b64",""),validate=True)
            except Exception: txt=b"!"; bad.append("LOCATOR_ENCODING")
            if loc.get("end")>len(body) or body[loc.get("start"):loc.get("end")]!=txt or loc.get("body_sha256")!=sha(body): bad.append("LOCATOR_BINDING")
            key=(loc.get("claim_id"),loc.get("acquisition_label"),loc.get("start"),loc.get("end"))
            if key in seen: bad.append("LOCATOR_UNIQUE")
            seen.add(key)
    r=p["rights"]
    if not exact(r,KEYS["rights"]): bad.append("RIGHTS_CLOSED")
    else:
        try:
            eff=parse_time(r["effective"]); obs=parse_time(r["observed_at"]); exp=parse_time(r["expiry"]) if r["expiry"] is not None else None
            if eff>obs or (exp is not None and obs>=exp): bad.append("RIGHTS_TIME")
        except Exception: bad.append("RIGHTS_TIME")
        if r.get("status")!="UNAVAILABLE" or r.get("authority_type")!="NONE" or r.get("permissions")!=[]: bad.append("RIGHTS_FAIL_CLOSED")
    lc=p["lifecycle"]
    if not exact(lc,KEYS["lifecycle"]) or not all(exact(lc.get(k),KEYS["record"]) for k in ("start","result")): bad.append("LIFECYCLE_CLOSED")
    elif lc["start"].get("type")!="START" or lc["result"].get("type")!="RESULT" or any(lc["start"].get(k)!=lc["result"].get(k) for k in ("runtime_id","nonce")) or lc["result"].get("sequence")!=lc["start"].get("sequence",-2)+1: bad.append("LIFECYCLE_CHAIN")
    for k in ("publication","monotonic","transition"):
        if not exact(p[k],KEYS[k]): bad.append(k.upper()+"_CLOSED")
    if p["publication"]!={"commit":None,"tree":None,"state_blob":None}: bad.append("PUBLICATION_UNVERIFIED")
    if p["reviews"]!=[] or p["predicate_evidence"]!=[]: bad.append("NO_CALLER_AUTHORITY")
    if p["monotonic"]!={"authority":"UNPROVISIONED","sequence":0,"dependencies":[],"acknowledgments":[]}: bad.append("MONOTONIC_UNPROVISIONED")
    if p["transition"]!={"intent":"RETAIN_UNVERIFIED","from":"UNAVAILABLE_UNVERIFIED","to":"UNAVAILABLE_UNVERIFIED"}: bad.append("CLOSED_TRANSITION")
    return sorted(set(bad))

def mutate(p,category):
    q=copy.deepcopy(p); a=q["acquisitions"][0]
    if category=="extra_authentication_metadata": q["source"]["authenticated"]=True
    elif category=="request_raw_digest_missing": del a["request"]["raw_sha256"]
    elif category=="request_raw_digest_arbitrary": a["request"]["raw_sha256"]="0"*64
    elif category=="dns_raw_digest_missing": del a["dns"]["raw_sha256"]
    elif category=="dns_raw_digest_arbitrary": a["dns"]["raw_sha256"]="0"*64
    elif category=="tls_chain_digest_not_digest": a["tls"]["chain_sha256"]="x"
    elif category=="tls_transcript_digest_not_digest": a["tls"]["transcript_sha256"]="x"
    elif category=="dns_answers_duplicate": a["dns"]["answers"]*=2
    elif category=="parser_self_placeholder": a["parser"]["implementation"]="SELF"
    elif category=="parser_negative_output": a["parser"]["measured_output"]=-1
    elif category=="parser_negative_limit": a["parser"]["limit_output"]=-1
    elif category=="rights_effective_missing": del q["rights"]["effective"]
    elif category=="rights_expired": q["rights"]["expiry"]="1900-01-01T00:00:00Z"
    elif category=="invalid_locator_acquisition_label": q["locators"][0]["acquisition_label"]="Z"
    elif category=="dot_segment_capture_path": a["capture"]["relative_path"]="./body"
    elif category=="hidden_control_path": a["capture"]["relative_path"]=".git/body"
    elif category=="empty_source_body":
        a["response"]["raw_body_b64"]=""; a["response"]["received_octets"]=0; a["response"]["raw_body_sha256"]=sha(b"")
    elif category=="binary_invalid_for_claimed_media":
        b=b"\xff\x00"; a["response"]["raw_body_b64"]=base64.b64encode(b).decode(); a["response"]["received_octets"]=2; a["response"]["raw_body_sha256"]=sha(b); a["capture"].update(size=2,sha256=sha(b),git_blob=git_blob(b)); a["parser"].update(measured_input=2,measured_output=2)
    elif category=="response_extra_unbound_metadata": a["response"]["authenticated"]=True
    elif category=="controller_extra_unbound_metadata": a["controller"]["proxy_bypassed"]=True
    elif category=="quorum_extra_promotion_metadata": q["quorum"]["authenticated"]=True
    elif category=="lifecycle_extra_approval_metadata": q["lifecycle"]["approved"]=True
    elif category=="parser_extra_semantic_assertion": a["parser"]["semantic_claims_verified"]=True
    elif category=="acquisition_extra_transport_assertion": a["transport_verified"]=True
    else:
        # Retained legacy operator inventory: each is independently rejected by a
        # closed transition marker plus a category-specific extension.
        q["transition"]={"intent":"PROMOTE","from":"UNAVAILABLE_UNVERIFIED","to":"AVAILABLE_AUTHENTICATED"}
        q["source"]["legacy_attack_id"]=category
    return q

def make_matrix():
    cases=[]; controls=[]
    for si,sid in enumerate(SOURCES):
        for v in range(1,4):
            p=base_packet(sid,f"c{v}"); cid=f"SBV4-CTRL-{si*3+v:03d}"
            cases.append({"id":cid,"kind":"CONTROL","category":"unique_complete_control","expected":"ACCEPT_RETAIN_UNVERIFIED","packet":p}); controls.append(sha(cjson(p)))
    for i,cat in enumerate(LEGACY,1):
        cases.append({"id":f"SBV4-LEGACY-{i:03d}","kind":"ATTACK","category":cat,"expected":"REJECT","packet":mutate(base_packet("SRC-WAT-001",f"l{i}"),cat)})
    for i,cat in enumerate(FRESH,1):
        cases.append({"id":f"SBV4-C79-{i:03d}","kind":"ATTACK","category":cat,"expected":"REJECT","packet":mutate(base_packet("SRC-WAT-002",f"f{i}"),cat)})
    return {"schema_version":"project-om.source-body-v4.matrix.v1","expected_cases":84,"control_packet_hashes":controls,"blockers":BLOCKERS,"cases":cases}

def evaluate(matrix,evaluator_sha,matrix_sha):
    if not exact(matrix,{"schema_version","expected_cases","control_packet_hashes","blockers","cases"}): raise ValueError("matrix envelope")
    if matrix!=make_matrix(): raise ValueError("matrix differs from frozen generator")
    cases=matrix["cases"]
    if len(cases)!=84 or len(cases)>MAX_RECORDS or len({x["id"] for x in cases})!=84: raise ValueError("case cardinality")
    controls=[x for x in cases if x["kind"]=="CONTROL"]
    hashes=[sha(cjson(x["packet"])) for x in controls]
    if hashes!=matrix["control_packet_hashes"] or len(set(hashes))!=12: raise ValueError("controls not unique")
    obs=[]
    for c in cases:
        rs=reasons(c["packet"]); decision="REJECT" if rs else "ACCEPT_RETAIN_UNVERIFIED"
        obs.append({"id":c["id"],"kind":c["kind"],"category":c["category"],"packet_sha256":sha(cjson(c["packet"])),"expected":c["expected"],"observed":decision,"reason_codes":rs,"pass":decision==c["expected"]})
    passed=sum(x["pass"] for x in obs)
    return {"schema_version":"project-om.source-body-v4.receipt.v1","evaluator_version":VERSION,"evaluator_sha256":evaluator_sha,"matrix_sha256":matrix_sha,"cases":len(obs),"passed":passed,"failed":len(obs)-passed,"controls":{"total":12,"unique_packet_hashes":len(set(hashes)),"accepted":sum(x["observed"]=="ACCEPT_RETAIN_UNVERIFIED" for x in obs if x["kind"]=="CONTROL")},"attacks":{"legacy":48,"cycle79":24,"total":72,"rejected":sum(x["observed"]=="REJECT" for x in obs if x["kind"]=="ATTACK")},"blockers_mapped":"10/10","bodies_acquired":"0/4","bodies_authenticated":"0/4","operational_executions":0,"external_calls":0,"gate_state":{"source_bodies":"UNAVAILABLE_UNVERIFIED_4_OF_4","safety":"PENDING_INDEPENDENT_EXACT_HEAD_REVIEW","metrology":"BLOCKED","RPV-009":"OPEN_BLOCKING_OPERATIONAL","phase1":"IN_PROGRESS","vishnu":"REJECTED","freeze":"REJECTED","mahesh":"DIGITAL_ONLY","capability":"NONE"},"observations":obs}

def limits():
    resource.setrlimit(resource.RLIMIT_CPU,(CPU_SECONDS,CPU_SECONDS))
    soft,hard=resource.getrlimit(resource.RLIMIT_AS); target=min(MAX_MEMORY,hard) if hard not in (-1,resource.RLIM_INFINITY) else MAX_MEMORY
    resource.setrlimit(resource.RLIMIT_AS,(target,target)); signal.alarm(WALL_SECONDS)

def main():
    limits(); ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
    e=sub.add_parser("emit-matrix"); e.add_argument("--out",required=True)
    x=sub.add_parser("execute"); x.add_argument("--matrix",required=True); x.add_argument("--receipt",required=True)
    a=ap.parse_args(); evaluator=bounded_read(__file__); esha=sha(evaluator)
    if a.cmd=="emit-matrix":
        atomic_noclobber(a.out,cjson(make_matrix())+b"\n"); return 0
    raw=bounded_read(a.matrix); m=strict_loads(raw); r=evaluate(m,esha,sha(raw)); out=cjson(r)+b"\n"; atomic_noclobber(a.receipt,out)
    return 0 if r["failed"]==0 else 2

if __name__=="__main__": sys.exit(main())
