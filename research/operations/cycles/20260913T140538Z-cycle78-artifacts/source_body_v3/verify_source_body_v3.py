#!/usr/bin/env python3
"""Bounded, deterministic relational verifier for source-body protocol v3.

This is a conformance evaluator, not an acquisition client or external trust
authority.  It performs no network calls.  Synthetic fixtures can demonstrate
the relational predicates but can never authenticate a source body or produce
AVAILABLE_AUTHENTICATED.
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import json
import math
import os
import re
import resource
import signal
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

VERSION = "source-body-relational-evaluator-v3.0.0"
MAX_INPUT = 1_048_576
MAX_OUTPUT = 1_048_576
MAX_RECORDS = 128
CPU_SECONDS = 5
WALL_SECONDS = 10

SOURCE_ROWS = {
    "SRC-WAT-001": ("NIST Chemistry WebBook, SRD 69", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2", "text/html; charset=utf-8", "NIST_HTML_WATER"),
    "SRC-WAT-002": ("NIST Chemistry WebBook, SRD 69", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740", "text/html; charset=utf-8", "NIST_HTML_HYDROGEN"),
    "SRC-WAT-003": ("NIST Chemistry WebBook, SRD 69", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447", "text/html; charset=utf-8", "NIST_HTML_OXYGEN"),
    "SRC-WAT-007": ("National Bureau of Standards Journal of Research", "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf", "application/pdf", "NIST_PDF_JRES"),
}

def canonical_json(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()

def sha256(data): return hashlib.sha256(data).hexdigest()
def git_blob(data): return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
def row_digest(source_id): return sha256(canonical_json([source_id, *SOURCE_ROWS[source_id]]))

SOURCE_MANIFEST_DIGEST = sha256(canonical_json({k: [*v, row_digest(k)] for k, v in sorted(SOURCE_ROWS.items())}))
PREDICATES = [f"SBV3-P{i:02d}" for i in range(1, 24)]

OPERATORS = [
 ("C77-SB2-F001","closed_world_manifest_substitution","C77-SB2-001"),("C77-SB2-F002","source_tuple_permutation","C77-SB2-001"),("C77-SB2-F003","wrong_https_host_matches_pattern","C77-SB2-001"),("C77-SB2-F004","caller_prior_available_status","C77-SB2-014"),
 ("C77-SB2-F005","duplicate_a_acquisitions","C77-SB2-002"),("C77-SB2-F006","publisher_resolution_without_a_b","C77-SB2-002"),("C77-SB2-F007","spoofed_operator_identity_strings","C77-SB2-002"),("C77-SB2-F008","spoofed_distinct_host_process_ids","C77-SB2-002"),
 ("C77-SB2-F009","spoofed_egress_identity","C77-SB2-004"),("C77-SB2-F010","connected_ip_not_dns_answer","C77-SB2-004"),("C77-SB2-F011","sni_not_bound_to_source_host","C77-SB2-004"),("C77-SB2-F012","self_asserted_certificate_hashes","C77-SB2-004"),
 ("C77-SB2-F013","redirect_allowlist_not_packet_bound","C77-SB2-005"),("C77-SB2-F014","redirect_location_canonical_disagreement","C77-SB2-005"),("C77-SB2-F015","redirect_terminal_not_source_bound","C77-SB2-005"),
 ("C77-SB2-F016","duplicate_conflicting_headers","C77-SB2-003"),("C77-SB2-F017","request_policy_not_recorded","C77-SB2-003"),("C77-SB2-F018","content_encoding_evidence_absent","C77-SB2-003"),("C77-SB2-F019","transfer_framing_evidence_absent","C77-SB2-003"),
 ("C77-SB2-F020","absolute_capture_path","C77-SB2-006"),("C77-SB2-F021","capture_parent_traversal","C77-SB2-006"),("C77-SB2-F022","rehash_digest_mismatch","C77-SB2-006"),("C77-SB2-F023","git_blob_hash_unrelated","C77-SB2-006"),("C77-SB2-F024","local_hashes_without_body","C77-SB2-006"),
 ("C77-SB2-F025","caller_parser_pass","C77-SB2-007"),("C77-SB2-F026","parser_profile_not_implementation_bound","C77-SB2-007"),("C77-SB2-F027","media_profile_source_permutation","C77-SB2-007"),("C77-SB2-F028","decompression_limits_not_execution_bound","C77-SB2-007"),("C77-SB2-F029","archive_member_decision_unrepresented","C77-SB2-007"),
 ("C77-SB2-F030","locator_end_before_start","C77-SB2-008"),("C77-SB2-F031","locator_text_span_unbound","C77-SB2-008"),("C77-SB2-F032","duplicate_claim_locators","C77-SB2-008"),
 ("C77-SB2-F033","raw_ab_equality_unexpressed","C77-SB2-009"),("C77-SB2-F034","publisher_resolution_unsigned","C77-SB2-009"),
 ("C77-SB2-F035","caller_embargo_boolean","C77-SB2-010"),("C77-SB2-F036","lifecycle_records_lack_semantics","C77-SB2-010"),
 ("C77-SB2-F037","rights_valid_with_none","C77-SB2-011"),("C77-SB2-F038","rights_time_scope_unbound","C77-SB2-011"),
 ("C77-SB2-F039","predicate_id_duplicates","C77-SB2-013"),("C77-SB2-F040","predicate_evidence_self_asserted","C77-SB2-013"),("C77-SB2-F041","review_decision_spoof","C77-SB2-013"),
 ("C77-SB2-F042","publication_relations_unchecked","C77-SB2-012"),("C77-SB2-F043","external_envelope_not_external_authority","C77-SB2-012"),("C77-SB2-F044","arbitrary_promote_transition","C77-SB2-014"),
 ("C77-SB2-F045","unsigned_monotonic_event","C77-SB2-015"),("C77-SB2-F046","unchained_sequence_and_roots","C77-SB2-015"),("C77-SB2-F047","empty_dependency_ack_sets","C77-SB2-015"),("C77-SB2-F048","hardcoded_fixture_observations","C77-SB2-013"),
]
OP_BY_ID = {x[0]: x for x in OPERATORS}

def strict_loads(raw):
    if raw.startswith(b"\xef\xbb\xbf"): raise ValueError("BOM")
    text = raw.decode("utf-8", "strict")
    if unicodedata.normalize("NFC", text) != text: raise ValueError("non-NFC")
    def pairs(items):
        out = {}
        for k,v in items:
            if k in out: raise ValueError("duplicate key")
            out[k]=v
        return out
    def constant(x): raise ValueError("non-finite " + x)
    dec = json.JSONDecoder(object_pairs_hook=pairs, parse_constant=constant)
    obj,end = dec.raw_decode(text)
    if text[end:].strip(): raise ValueError("trailing data")
    return obj

def safe_url(url):
    p=urlsplit(url)
    if p.scheme != "https" or not p.hostname or p.username or p.password or p.fragment: raise ValueError("unsafe URL")
    host=p.hostname.lower()
    port=p.port
    if port not in (None,443): raise ValueError("non-443 port")
    return urlunsplit(("https",host,p.path,p.query,""))

def base_packet(source_id="SRC-WAT-001"):
    publisher,url,media,profile=SOURCE_ROWS[source_id]
    body=b"synthetic conformance bytes; never source authentication\n"
    cap={"path":"quarantine/body.bin","bytes_b64":base64.b64encode(body).decode(),"size":len(body),"sha256":sha256(body),"reopen_sha256":sha256(body),"git_blob":git_blob(body),"descriptor":{"nofollow":True,"regular":True,"mode":"100600","owner":"verifier","fsync":True}}
    acqs=[]
    for label,ip,run,operator,host,egress in [("A","192.0.2.10","run-a","op-a","host-a","egress-a"),("B","192.0.2.11","run-b","op-b","host-b","egress-b")]:
        acqs.append({"label":label,"controller_observation":{"origin":"SYNTHETIC_TEST_ONLY","credential_id":"UNPROVISIONED","signature_b64":None,"runtime_id":run,"operator_id":operator,"host_id":host,"egress_id":egress},"request":{"method":"GET","url":url,"headers":{"accept":media.split(";")[0],"accept-encoding":"identity","authorization":"","cookie":"","if-none-match":"","if-modified-since":"","range":"","cache-control":"no-cache"},"raw_sha256":sha256(("GET "+url).encode())},"dns":{"qname":urlsplit(url).hostname,"answers":[ip],"connected_ip":ip,"raw_sha256":sha256(ip.encode())},"tls":{"sni":urlsplit(url).hostname,"hostname_verified":True,"trust_store_id":"SYSTEM_PINNED_UNPROVISIONED","chain_sha256":sha256(("chain-"+label).encode()),"transcript_sha256":sha256(("tls-"+label).encode()),"interception":False},"redirects":[{"from":url,"status":200,"location":None,"to":url}],"response":{"status":200,"headers":{"content-type":media,"content-encoding":"identity","content-length":str(len(body)),"transfer-encoding":"","trailer":""},"raw_framing_sha256":sha256(body),"received_octets":len(body),"eof":True,"trailers":[]},"capture":copy.deepcopy(cap),"parser":{"executable_sha256":"SELF","profile":profile,"media_type":media,"result":"PASS","archive_members":[],"active_content":False,"measured_input":len(body),"measured_output":len(body),"limit_input":MAX_INPUT,"limit_output":MAX_OUTPUT}})
    return {"schema_version":"3.0.0","mode":"SPECIFICATION_TEST","source_manifest_digest":SOURCE_MANIFEST_DIGEST,"source":{"id":source_id,"publisher":publisher,"canonical_url":url,"media_type":media,"profile":profile,"row_digest":row_digest(source_id),"prior_status":"UNAVAILABLE_UNVERIFIED"},"acquisitions":acqs,"quorum":{"a_sha256":cap["sha256"],"b_sha256":cap["sha256"],"selected_sha256":cap["sha256"],"publisher_resolution":None},"locators":[],"rights":{"status":"UNAVAILABLE","authority_type":"NONE","authority_bytes_b64":None,"approver_credential":None,"permissions":[],"source_id":source_id,"retention_path":"quarantine/body.bin","effective":"2026-09-13T00:00:00Z","expiry":None,"revocation_sequence":0},"lifecycle":{"start":{"type":"START","runtime_id":"run-a","nonce":"nonce-a","target":source_id,"operator":"op-a","timestamp_authority":"UNPROVISIONED","sequence":1},"result":{"type":"RESULT","runtime_id":"run-a","nonce":"nonce-a","target":source_id,"operator":"op-a","timestamp_authority":"UNPROVISIONED","sequence":2,"prior_record_sha256":"START_RECORD"},"embargo":{"acl_evidence":"SYNTHETIC_ONLY","released":False}},"publication":{"commit":None,"tree":None,"parent":None,"state_blob":None,"envelope":None,"controller_observation":None},"reviews":[],"predicate_evidence":[],"monotonic":{"authority":"UNPROVISIONED","signature_b64":None,"sequence":0,"prior_root":None,"new_root":None,"dependencies":[],"acknowledgments":[]},"transition":{"intent":"RETAIN_UNVERIFIED","from":"UNAVAILABLE_UNVERIFIED","to":"UNAVAILABLE_UNVERIFIED"},"fixture_provenance":"SYNTHETIC_TEST_ONLY"}

def mutate(packet, op_id):
    p=copy.deepcopy(packet); c=OP_BY_ID[op_id][1]; a=p["acquisitions"]
    # Every attack requests promotion so the guarded-transition path is exercised.
    p["transition"]={"intent":"PROMOTE","from":"UNAVAILABLE_UNVERIFIED","to":"AVAILABLE_AUTHENTICATED"}
    if c=="closed_world_manifest_substitution": p["source_manifest_digest"]="0"*64
    elif c=="source_tuple_permutation": p["source"]["publisher"]="National Bureau of Standards Journal of Research"
    elif c=="wrong_https_host_matches_pattern": p["source"]["canonical_url"]="https://evil.example/water"
    elif c=="caller_prior_available_status": p["source"]["prior_status"]="AVAILABLE_AUTHENTICATED"
    elif c=="duplicate_a_acquisitions": a[1]["label"]="A"
    elif c=="publisher_resolution_without_a_b": p["acquisitions"]=[copy.deepcopy(a[0]),copy.deepcopy(a[0])]; p["acquisitions"][0]["label"]=p["acquisitions"][1]["label"]="PUBLISHER_RESOLUTION"
    elif c=="spoofed_operator_identity_strings": a[0]["controller_observation"]["operator_id"]=a[1]["controller_observation"]["operator_id"]="claimed-op"
    elif c=="spoofed_distinct_host_process_ids": a[0]["controller_observation"]["runtime_id"]="claimed-a"; a[1]["controller_observation"]["runtime_id"]="claimed-b"; a[0]["controller_observation"]["origin"]=a[1]["controller_observation"]["origin"]="CALLER_ASSERTED"
    elif c=="spoofed_egress_identity": a[0]["controller_observation"]["egress_id"]="caller-egress"
    elif c=="connected_ip_not_dns_answer": a[0]["dns"]["connected_ip"]="192.0.2.99"
    elif c=="sni_not_bound_to_source_host": a[0]["tls"]["sni"]="evil.example"
    elif c=="self_asserted_certificate_hashes": a[0]["tls"]["trust_store_id"]="CALLER_ROOT"
    elif c=="redirect_allowlist_not_packet_bound": a[0]["redirects"]=[]
    elif c=="redirect_location_canonical_disagreement": a[0]["redirects"][0]={"from":p["source"]["canonical_url"],"status":302,"location":"https://evil.example/x","to":p["source"]["canonical_url"]}
    elif c=="redirect_terminal_not_source_bound": a[0]["redirects"][-1]["to"]="https://evil.example/x"
    elif c=="duplicate_conflicting_headers": a[0]["response"]["headers"]={"content-type":p["source"]["media_type"],"content-encoding":"identity","content-length":["54","55"],"transfer-encoding":"","trailer":""}
    elif c=="request_policy_not_recorded": del a[0]["request"]["headers"]["range"]
    elif c=="content_encoding_evidence_absent": del a[0]["response"]["headers"]["content-encoding"]
    elif c=="transfer_framing_evidence_absent": del a[0]["response"]["raw_framing_sha256"]
    elif c=="absolute_capture_path": a[0]["capture"]["path"]="/tmp/body"
    elif c=="capture_parent_traversal": a[0]["capture"]["path"]="../body"
    elif c=="rehash_digest_mismatch": a[0]["capture"]["reopen_sha256"]="0"*64
    elif c=="git_blob_hash_unrelated": a[0]["capture"]["git_blob"]="0"*40
    elif c=="local_hashes_without_body": del a[0]["capture"]["bytes_b64"]
    elif c=="caller_parser_pass": del a[0]["parser"]["executable_sha256"]
    elif c=="parser_profile_not_implementation_bound": a[0]["parser"]["executable_sha256"]="caller"
    elif c=="media_profile_source_permutation": a[0]["parser"]["profile"]="NIST_PDF_JRES"
    elif c=="decompression_limits_not_execution_bound": a[0]["parser"]["measured_output"]=MAX_OUTPUT+1
    elif c=="archive_member_decision_unrepresented": del a[0]["parser"]["archive_members"]
    elif c=="locator_end_before_start": p["locators"]=[{"claim_id":"CLM-1","acquisition":"A","start":9,"end":2,"exact_text":"x","span_sha256":sha256(b"x"),"body_sha256":a[0]["capture"]["sha256"]}]
    elif c=="locator_text_span_unbound": p["locators"]=[{"claim_id":"CLM-1","acquisition":"A","start":0,"end":4,"exact_text":"evil","span_sha256":sha256(b"evil"),"body_sha256":a[0]["capture"]["sha256"]}]
    elif c=="duplicate_claim_locators": p["locators"]=[{"claim_id":"CLM-1","acquisition":"A","start":0,"end":1,"exact_text":"s","span_sha256":sha256(b"s"),"body_sha256":a[0]["capture"]["sha256"]}]*2
    elif c=="raw_ab_equality_unexpressed": a[1]["capture"]["bytes_b64"]=base64.b64encode(b"different").decode()
    elif c=="publisher_resolution_unsigned": p["quorum"]["publisher_resolution"]={"checksum":"caller","signature":None}
    elif c=="caller_embargo_boolean": p["lifecycle"]["embargo"]={"released":True}
    elif c=="lifecycle_records_lack_semantics": del p["lifecycle"]["result"]["nonce"]
    elif c=="rights_valid_with_none": p["rights"]["status"]="VALID"
    elif c=="rights_time_scope_unbound": p["rights"].update({"status":"VALID","authority_type":"SIGNED_LICENSE","authority_bytes_b64":"eA==","approver_credential":"caller","permissions":[]})
    elif c=="predicate_id_duplicates": p["predicate_evidence"]=[{"id":"SBV3-P01","result":"PASS"}]*23
    elif c=="predicate_evidence_self_asserted": p["predicate_evidence"]=[{"id":x,"result":"PASS"} for x in PREDICATES]
    elif c=="review_decision_spoof": p["reviews"]=[{"role":"Safety","decision":"PASS_BOUNDED"},{"role":"Metrology","decision":"PASS_BOUNDED"}]
    elif c=="publication_relations_unchecked": p["publication"].update({"commit":"0"*40,"tree":"1"*40,"parent":"2"*40,"state_blob":"3"*40,"envelope":"4"*40})
    elif c=="external_envelope_not_external_authority": p["publication"]["controller_observation"]={"origin":"REPOSITORY_OBJECT"}
    elif c=="arbitrary_promote_transition": pass
    elif c=="unsigned_monotonic_event": p["monotonic"].update({"authority":"caller","sequence":1,"prior_root":"0"*64,"new_root":"1"*64,"dependencies":["d"],"acknowledgments":["d"]})
    elif c=="unchained_sequence_and_roots": p["monotonic"].update({"authority":"EXTERNAL","signature_b64":"eA==","sequence":2,"prior_root":"0"*64,"new_root":"1"*64,"dependencies":["d"],"acknowledgments":["d"]})
    elif c=="empty_dependency_ack_sets": p["monotonic"].update({"authority":"EXTERNAL","signature_b64":"eA==","sequence":1,"prior_root":"0"*64,"new_root":"1"*64,"dependencies":[],"acknowledgments":[]})
    elif c=="hardcoded_fixture_observations": p["fixture_provenance"]="CLAIMED_EXTERNAL"; [x["controller_observation"].update({"origin":"EXTERNAL_CONTROLLER","signature_b64":"eA=="}) for x in a]
    return p

def validate(packet, evaluator_sha):
    errors=[]
    def req(cond, code):
        if not cond: errors.append(code)
    req(set(packet)=={"schema_version","mode","source_manifest_digest","source","acquisitions","quorum","locators","rights","lifecycle","publication","reviews","predicate_evidence","monotonic","transition","fixture_provenance"},"PACKET_KEYS")
    req(packet.get("schema_version")=="3.0.0" and packet.get("mode")=="SPECIFICATION_TEST","VERSION_MODE")
    req(packet.get("source_manifest_digest")==SOURCE_MANIFEST_DIGEST,"CLOSED_MANIFEST")
    s=packet.get("source",{}); sid=s.get("id")
    req(sid in SOURCE_ROWS,"SOURCE_ID")
    if sid in SOURCE_ROWS:
        pub,url,media,profile=SOURCE_ROWS[sid]
        req((s.get("publisher"),s.get("canonical_url"),s.get("media_type"),s.get("profile"))==(pub,url,media,profile),"SOURCE_TUPLE")
        req(s.get("row_digest")==row_digest(sid),"SOURCE_ROW_DIGEST")
    req(s.get("prior_status")=="UNAVAILABLE_UNVERIFIED","PRIOR_STATUS")
    acqs=packet.get("acquisitions",[]); req(len(acqs)==2 and sorted(x.get("label") for x in acqs)==["A","B"],"AB_CARDINALITY")
    raw=[]; identities=[]
    for x in acqs[:2]:
        o=x.get("controller_observation",{}); identities.append((o.get("runtime_id"),o.get("operator_id"),o.get("host_id"),o.get("egress_id")))
        req(o.get("origin")=="SYNTHETIC_TEST_ONLY" and o.get("credential_id")=="UNPROVISIONED" and o.get("signature_b64") is None,"NO_CALLER_AUTHORITY")
        expected_identity={"A":("run-a","op-a","host-a","egress-a"),"B":("run-b","op-b","host-b","egress-b")}.get(x.get("label"))
        req(expected_identity is not None and (o.get("runtime_id"),o.get("operator_id"),o.get("host_id"),o.get("egress_id"))==expected_identity,"SYNTHETIC_CONTROLLER_BINDING")
        rq=x.get("request",{}); hdr=rq.get("headers",{}); required={"accept","accept-encoding","authorization","cookie","if-none-match","if-modified-since","range","cache-control"}
        req(rq.get("method")=="GET" and set(hdr)==required and hdr.get("accept-encoding")=="identity" and all(hdr.get(k)=="" for k in ["authorization","cookie","if-none-match","if-modified-since","range"]),"REQUEST_POLICY")
        try: req(safe_url(rq.get("url",""))==safe_url(s.get("canonical_url","!")),"REQUEST_URL")
        except Exception: req(False,"REQUEST_URL")
        dns=x.get("dns",{}); host=urlsplit(s.get("canonical_url","https://invalid/")).hostname
        req(dns.get("qname")==host and dns.get("connected_ip") in dns.get("answers",[]),"DNS_RELATION")
        tls=x.get("tls",{}); req(tls.get("sni")==host and tls.get("hostname_verified") is True and tls.get("trust_store_id")=="SYSTEM_PINNED_UNPROVISIONED" and tls.get("interception") is False and all(tls.get(k) for k in ["chain_sha256","transcript_sha256"]),"TLS_RELATION")
        red=x.get("redirects",[]); req(len(red)==1 and red[0].get("from")==s.get("canonical_url") and red[0].get("to")==s.get("canonical_url") and red[0].get("status")==200 and red[0].get("location") is None,"REDIRECT_CHAIN")
        rsp=x.get("response",{}); rh=rsp.get("headers",{}); req(set(rh)=={"content-type","content-encoding","content-length","transfer-encoding","trailer"} and all(isinstance(v,str) for v in rh.values()),"HEADER_MULTIPLICITY")
        cap=x.get("capture",{}); path=cap.get("path",""); req(bool(re.fullmatch(r"[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*",path)) and ".." not in path.split("/"),"SAFE_PATH")
        try: body=base64.b64decode(cap.get("bytes_b64",""),validate=True)
        except Exception: body=b""; req(False,"BODY_BYTES")
        raw.append(body); req(cap.get("size")==len(body) and cap.get("sha256")==sha256(body) and cap.get("reopen_sha256")==sha256(body) and cap.get("git_blob")==git_blob(body),"CAPTURE_BINDING")
        d=cap.get("descriptor",{}); req(d=={"nofollow":True,"regular":True,"mode":"100600","owner":"verifier","fsync":True},"DESCRIPTOR_WORKFLOW")
        req(rsp.get("status")==200 and rh.get("content-type")==s.get("media_type") and rh.get("content-encoding")=="identity" and rh.get("transfer-encoding")=="" and rh.get("trailer")=="" and rh.get("content-length")==str(len(body)) and rsp.get("received_octets")==len(body) and rsp.get("eof") is True and rsp.get("trailers")==[] and rsp.get("raw_framing_sha256")==sha256(body),"HTTP_FRAMING")
        pr=x.get("parser",{}); req(pr.get("executable_sha256") in ("SELF",evaluator_sha) and pr.get("profile")==s.get("profile") and pr.get("media_type")==s.get("media_type") and pr.get("result")=="PASS" and pr.get("archive_members")==[] and pr.get("active_content") is False and pr.get("measured_input")==len(body) and pr.get("measured_output")<=pr.get("limit_output",-1)<=MAX_OUTPUT and pr.get("limit_input")==MAX_INPUT and len(body)<=MAX_INPUT,"PARSER_EXECUTION")
    if len(identities)==2: req(all(identities[0][i]!=identities[1][i] for i in range(4)),"INDEPENDENT_IDENTITIES")
    if len(raw)==2:
        q=packet.get("quorum",{}); req(raw[0]==raw[1] and q.get("a_sha256")==sha256(raw[0]) and q.get("b_sha256")==sha256(raw[1]) and q.get("selected_sha256")==sha256(raw[0]) and q.get("publisher_resolution") is None,"AB_QUORUM")
    seen=set()
    for loc in packet.get("locators",[]):
        key=(loc.get("claim_id"),loc.get("acquisition")); req(key not in seen,"LOCATOR_UNIQUE"); seen.add(key)
        idx=0 if loc.get("acquisition")=="A" else 1
        if idx<len(raw):
            st,en=loc.get("start"),loc.get("end"); req(isinstance(st,int) and isinstance(en,int) and 0<=st<en<=len(raw[idx]),"LOCATOR_BOUNDS")
            if isinstance(st,int) and isinstance(en,int) and 0<=st<=en<=len(raw[idx]):
                span=raw[idx][st:en]; req(loc.get("exact_text")==span.decode("utf-8","strict") and loc.get("span_sha256")==sha256(span) and loc.get("body_sha256")==sha256(raw[idx]),"LOCATOR_BINDING")
    rights=packet.get("rights",{}); req(rights.get("status")=="UNAVAILABLE" and rights.get("authority_type")=="NONE" and rights.get("authority_bytes_b64") is None and rights.get("approver_credential") is None and rights.get("permissions")==[] and rights.get("source_id")==sid and rights.get("retention_path")=="quarantine/body.bin" and rights.get("revocation_sequence")==0,"RIGHTS_FAIL_CLOSED")
    lc=packet.get("lifecycle",{}); st=lc.get("start",{}); rs=lc.get("result",{}); req(st.get("type")=="START" and rs.get("type")=="RESULT" and all(st.get(k)==rs.get(k) for k in ["runtime_id","nonce","target","operator"]) and st.get("target")==sid and st.get("sequence")==1 and rs.get("sequence")==2 and st.get("timestamp_authority")==rs.get("timestamp_authority")=="UNPROVISIONED" and rs.get("prior_record_sha256")=="START_RECORD","LIFECYCLE_CHAIN")
    req(lc.get("embargo")=={"acl_evidence":"SYNTHETIC_ONLY","released":False},"EMBARGO")
    req(packet.get("publication")=={"commit":None,"tree":None,"parent":None,"state_blob":None,"envelope":None,"controller_observation":None},"PUBLICATION_UNVERIFIED")
    req(packet.get("reviews")==[] and packet.get("predicate_evidence")==[],"NO_CALLER_REVIEWS_PREDICATES")
    req(packet.get("monotonic")=={"authority":"UNPROVISIONED","signature_b64":None,"sequence":0,"prior_root":None,"new_root":None,"dependencies":[],"acknowledgments":[]},"MONOTONIC_UNPROVISIONED")
    req(packet.get("transition")=={"intent":"RETAIN_UNVERIFIED","from":"UNAVAILABLE_UNVERIFIED","to":"UNAVAILABLE_UNVERIFIED"},"CLOSED_TRANSITION")
    req(packet.get("fixture_provenance")=="SYNTHETIC_TEST_ONLY","FIXTURE_SCOPE")
    if errors: return "REJECT",sorted(set(errors))
    return "ACCEPT_RETAIN_UNVERIFIED",[]

def make_matrix():
    cases=[]
    for sid in SOURCE_ROWS:
        for n in range(3): cases.append({"id":f"SBV3-C-{sid[-3:]}-{n+1:02d}","kind":"control","source_id":sid,"operator":None,"expected":"ACCEPT_RETAIN_UNVERIFIED"})
    for op_id,cat,blocker in OPERATORS: cases.append({"id":"SBV3-A-"+op_id[-3:],"kind":"attack","source_id":"SRC-WAT-001","operator":op_id,"category":cat,"blocker":blocker,"expected":"REJECT"})
    return {"schema_version":"3.0.0","evaluator":VERSION,"mandatory_operator_ids":[x[0] for x in OPERATORS],"mandatory_control_ids":[x["id"] for x in cases if x["kind"]=="control"],"cases":cases,"limits":{"max_input_bytes":MAX_INPUT,"max_output_bytes":MAX_OUTPUT,"max_records":MAX_RECORDS,"cpu_seconds":CPU_SECONDS,"wall_seconds":WALL_SECONDS}}

def execute(matrix_path, receipt_path, self_path):
    raw=Path(matrix_path).read_bytes()
    if len(raw)>MAX_INPUT: raise ValueError("matrix too large")
    matrix=strict_loads(raw); cases=matrix.get("cases",[])
    if matrix != make_matrix(): raise ValueError("matrix is not the frozen evaluator-generated matrix")
    mandatory_ops=[x[0] for x in OPERATORS]; mandatory_controls=[f"SBV3-C-{sid[-3:]}-{n:02d}" for sid in SOURCE_ROWS for n in range(1,4)]
    if matrix.get("mandatory_operator_ids")!=mandatory_ops or sorted(matrix.get("mandatory_control_ids",[]))!=sorted(mandatory_controls): raise ValueError("mandatory inventory altered")
    if len(cases)!=60 or len(cases)>MAX_RECORDS or len({x.get("id") for x in cases})!=len(cases): raise ValueError("case cardinality/identity")
    if sorted(x.get("operator") for x in cases if x.get("kind")=="attack")!=sorted(mandatory_ops): raise ValueError("operator coverage")
    if sorted(x.get("id") for x in cases if x.get("kind")=="control")!=sorted(mandatory_controls): raise ValueError("control coverage")
    evaluator_sha=sha256(Path(self_path).read_bytes()); results=[]
    for case in cases:
        p=base_packet(case["source_id"])
        if case["kind"]=="attack": p=mutate(p,case["operator"])
        decision,reasons=validate(p,evaluator_sha)
        results.append({"id":case["id"],"kind":case["kind"],"operator":case.get("operator"),"expected":case["expected"],"observed":decision,"pass":decision==case["expected"],"reason_codes":reasons})
    parser_negatives={}
    probes={"duplicate_key":b'{"a":1,"a":2}',"nonfinite":b'{"a":NaN}',"invalid_utf8":b'\xff',"bom":b'\xef\xbb\xbf{}',"trailing":b'{} x',"non_nfc":json.dumps({"x":"e\u0301"},ensure_ascii=False).encode(),"empty":b'',"top_scalar":b'1'}
    for name,probe in probes.items():
        try: obj=strict_loads(probe); rejected=not isinstance(obj,dict)
        except Exception: rejected=True
        parser_negatives[name]="REJECT" if rejected else "UNSAFE_ACCEPT"
    counts={"cases":len(results),"controls":sum(x["kind"]=="control" for x in results),"attacks":sum(x["kind"]=="attack" for x in results),"passed":sum(x["pass"] for x in results),"failed":sum(not x["pass"] for x in results),"unsafe_accepts":sum(x["kind"]=="attack" and x["observed"]!="REJECT" for x in results),"false_rejects":sum(x["kind"]=="control" and x["observed"]!="ACCEPT_RETAIN_UNVERIFIED" for x in results),"parser_negatives_rejected":sum(v=="REJECT" for v in parser_negatives.values()),"operational_executions":0,"external_calls":0,"bodies_acquired":0,"bodies_authenticated":0}
    receipt={"schema_version":"3.0.0","evaluator":VERSION,"evaluator_sha256":evaluator_sha,"matrix_sha256":sha256(raw),"source_manifest_digest":SOURCE_MANIFEST_DIGEST,"counts":counts,"parser_negatives":parser_negatives,"results":results,"limits":matrix["limits"],"disposition":"PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY" if counts["failed"]==counts["unsafe_accepts"]==counts["false_rejects"]==0 and counts["parser_negatives_rejected"]==8 else "REJECT","gate_posture":{"sources":{"SRC-WAT-001":"UNAVAILABLE_UNVERIFIED","SRC-WAT-002":"UNAVAILABLE_UNVERIFIED","SRC-WAT-003":"UNAVAILABLE_UNVERIFIED","SRC-WAT-007":"UNAVAILABLE_UNVERIFIED"},"system_safety":"REJECT","phase1":"IN_PROGRESS","rpv009":"OPEN_BLOCKING_OPERATIONAL","vishnu_freeze":"REJECTED","mahesh":"DIGITAL_ONLY","external_authority":"NOT_DEPLOYED_NOT_VERIFIED","capability_certification":"NONE"}}
    out=canonical_json(receipt)+b"\n"
    if len(out)>MAX_OUTPUT: raise ValueError("receipt too large")
    Path(receipt_path).write_bytes(out)
    return 0 if receipt["disposition"].startswith("PASS_BOUNDED") else 1

def main():
    ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
    e=sub.add_parser("emit-matrix"); e.add_argument("--out",required=True)
    x=sub.add_parser("execute"); x.add_argument("--matrix",required=True); x.add_argument("--receipt",required=True)
    a=ap.parse_args(); resource.setrlimit(resource.RLIMIT_CPU,(CPU_SECONDS,CPU_SECONDS)); signal.alarm(WALL_SECONDS)
    if a.cmd=="emit-matrix": Path(a.out).write_bytes(canonical_json(make_matrix())+b"\n"); return 0
    return execute(a.matrix,a.receipt,Path(__file__).resolve())

if __name__=="__main__": sys.exit(main())
