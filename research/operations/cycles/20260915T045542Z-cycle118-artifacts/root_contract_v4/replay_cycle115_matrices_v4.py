#!/usr/bin/env python3
"""Replay the 80-case Safety and 24-case Repro matrices against root contract v4."""
from __future__ import annotations

import copy, hashlib, importlib.util, json, os, pathlib, tempfile

HERE = pathlib.Path(__file__).resolve().parent
S = importlib.util.spec_from_file_location("root_v4", HERE / "root_contract_v4.py")
assert S and S.loader
M = importlib.util.module_from_spec(S); S.loader.exec_module(M)
RAW = (HERE / "cycle110-implementer-artifact-manifest.json").read_bytes()
DOC = M.load_bound_manifest_bytes(RAW)

def payloads(): return copy.deepcopy(DOC["payloads"])

def classify(fn):
    try: value = fn()
    except M.PayloadRootError as exc: return "typed_reject", str(exc)
    except BaseException as exc: return "untyped_error", type(exc).__name__
    return "accept", repr(value)[:120]

def run_safety():
    rows=[]
    def rec(case, expected, fn):
        outcome,detail=classify(fn); rows.append({"case":case,"expected":expected,"outcome":outcome,"passed":outcome==expected,"detail":detail})
    for case,fn in [
        ("exact-bound-body",lambda:M.load_bound_manifest_bytes(RAW)),
        ("exact-historical-root",lambda:M.payload_root(payloads())),
        ("reversed-order-same-root",lambda:M.payload_root(list(reversed(payloads())))),
        ("terminal-lf-significant",lambda:hashlib.sha256(M.canonical_preimage(payloads())[:-1]).hexdigest()!=M.BOUND_PAYLOAD_ROOT),
        ("domain-tag-significant",lambda:hashlib.sha256(b"project-om\0"+M.canonical_preimage(payloads())).hexdigest()!=M.BOUND_PAYLOAD_ROOT),
        ("unicode-normalization-is-identity",lambda:M.payload_root([{**payloads()[0],"path":"café/x"}])[0]!=M.BOUND_PAYLOAD_ROOT),
    ]: rec(case,"accept",fn)
    parser_cases=[
        ("raw-bytearray",bytearray(RAW)),("raw-memoryview",memoryview(RAW)),("raw-string",RAW.decode()),
        ("invalid-utf8",b"\xff"),("duplicate-root-key",b'{"x":1,"x":2}'),
        ("duplicate-nested-key",b'{"outer":{"x":1,"x":2}}'),("nan-token",b'{"x":NaN}'),
        ("infinity-token",b'{"x":Infinity}'),("negative-infinity-token",b'{"x":-Infinity}'),
        ("overflow-exponent-nonfinite",b'{"x":1e9999}'),("huge-integer-5000-digits",b'{"x":'+b"9"*5000+b'}'),
        ("deep-array-1200",b'{"x":'+b"["*1200+b"0"+b"]"*1200+b'}'),
        ("deep-object-1200",b'{"x":'+b'{"a":'*1200+b"0"+b"}"*1200+b'}'),
        ("wide-object-5000",("{"+",".join(f'\"k{i}\":{i}' for i in range(5000))+"}").encode()),
    ]
    for label,raw in parser_cases: rec(label,"typed_reject",lambda raw=raw:M.parse_json_document(raw))
    rec("oversized-bound-body-whitespace","typed_reject",lambda:M.load_bound_manifest_bytes(RAW+b" "*1_000_000))
    def root_raw(key,value):
        d=copy.deepcopy(DOC);d[key]=value;return json.dumps(d,ensure_ascii=False,indent=2).encode()+b"\n"
    for key,value in [("repository","other/repo"),("repository",1),("cycle_id","other-cycle"),("target_pr37_head","0"*40),("payload_commit","0"*40),("payload_root_sha256","0"*64),("manifest_published_last",1),("manifest_published_last",False),("verdict","PASS")]:
        rec(f"root-field-{key}-{type(value).__name__}","typed_reject",lambda key=key,value=value:M.load_bound_manifest_bytes(root_raw(key,value)))
    def changed(mutator):
        d=copy.deepcopy(DOC);mutator(d);return json.dumps(d,ensure_ascii=False,indent=2).encode()+b"\n"
    mutations=[("unknown-root-key",lambda d:d.__setitem__("unknown",1)),("missing-root-key",lambda d:d.pop("role")),
      ("missing-payload",lambda d:d["payloads"].pop()),("extra-payload",lambda d:d["payloads"].append({**d["payloads"][0],"path":"extra/file"})),
      ("manifest-self-inclusion",lambda d:d["payloads"].append({**d["payloads"][0],"path":"artifact-manifest.json"})),
      ("reordered-bound-body-byte-drift",lambda d:d["payloads"].reverse())]
    for label,mutator in mutations: rec(label,"typed_reject",lambda mutator=mutator:M.load_bound_manifest_bytes(changed(mutator)))
    entry_cases=[("path-null","path",None),("path-int","path",1),("path-empty","path",""),("path-absolute","path","/a"),("path-backslash","path","a\\b"),("path-dot","path","a/./b"),("path-dotdot","path","a/../b"),("path-double-slash","path","a//b"),("path-nul","path","a\0b"),("path-del","path","a\x7fb"),("path-lone-surrogate","path","bad\ud800/x"),("path-c1-nel","path","bad\u0085/x"),("path-bidi-rlo","path","bad\u202e/x"),("path-windows-drive-relative","path","C:alias"),("path-windows-reserved","path","CON/file"),("path-trailing-dot","path","alias./file"),("path-trailing-space","path","alias /file"),("sha-null","sha256",None),("sha-int","sha256",1),("sha-uppercase","sha256","A"*64),("sha-short","sha256","0"*63),("blob-null","git_blob_sha",None),("blob-int","git_blob_sha",1),("blob-uppercase","git_blob_sha","A"*40),("blob-short","git_blob_sha","0"*39),("size-bool","size_bytes",True),("size-false","size_bytes",False),("size-float","size_bytes",1.0),("size-string","size_bytes","1"),("size-null","size_bytes",None),("size-negative","size_bytes",-1),("size-too-large","size_bytes",2**63)]
    for label,key,value in entry_cases: rec(label,"typed_reject",lambda key=key,value=value:M.payload_root([{**payloads()[0],key:value}]))
    rec("duplicate-entry-path","typed_reject",lambda:M.payload_root([payloads()[0],payloads()[0]]))
    rec("unknown-entry-key","typed_reject",lambda:M.payload_root([{**payloads()[0],"unknown":1}]))
    rec("missing-entry-key","typed_reject",lambda:M.payload_root([{k:v for k,v in payloads()[0].items() if k!="sha256"}]))
    for label,value in [("payloads-none",None),("payloads-tuple",tuple(payloads())),("payloads-bytes",b"[]"),("entry-none",[None]),("entry-list",[[]])]:
        rec(label,"typed_reject",lambda value=value:M.payload_root(value))
    for label,value in [("symlink-manifest-alias","/tmp/alias"),("hardlink-manifest-alias","/tmp/hard"),("parent-segment-manifest-alias","/tmp/nested/../manifest")]:
        rec(label,"typed_reject",lambda value=value:M.load_bound_manifest(value))
    def stable():
        if not pathlib.Path("/proc/self/fd").is_dir():return True
        n=len(os.listdir("/proc/self/fd"))
        for _ in range(100):
            try:M.parse_json_document(b'{"x":NaN}')
            except M.PayloadRootError:pass
        return len(os.listdir("/proc/self/fd"))==n
    rec("fd-stability-100-typed-rejections","accept",stable)
    assert len(rows)==80,len(rows)
    return rows

def run_repro():
    rows=[]
    def rec(case,expected,fn):
        outcome,detail=classify(fn);rows.append({"case":case,"expected":expected,"outcome":outcome,"passed":outcome==expected,"detail":detail})
    rec("valid-bound-body","accept",lambda:M.load_bound_manifest_bytes(RAW))
    for label,raw in [("raw-bytearray",bytearray(RAW)),("raw-memoryview",memoryview(RAW)),("raw-text",RAW.decode()),("invalid-utf8",b'{"x":\xff}'),("top-duplicate",b'{"x":1,"x":2}'),("nested-duplicate",b'{"x":{"y":1,"y":2}}'),("nan",b'{"x":NaN}'),("infinity",b'{"x":Infinity}')]:rec(label,"typed_reject",lambda raw=raw:M.parse_json_document(raw))
    for label,raw in [("huge-integer-5000-digits",b'{"x":'+b"9"*5000+b'}'),("deep-json-10000",b'{"x":'+b"["*10000+b"0"+b"]"*10000+b'}'),("escaped-lone-surrogate-value",b'{"x":"\\ud800"}'),("escaped-lone-surrogate-key",b'{"\\udfff":1}')]:rec(label,"typed_reject",lambda raw=raw:M.parse_json_document(raw))
    for label,value in [("absolute","/a"),("backslash","a\\b"),("dot","a/./b"),("dotdot","a/../b"),("empty-segment","a//b"),("nul","a\0b"),("del","a\x7fb"),("lone-surrogate","bad\ud800/x")]:rec("path-"+label,"typed_reject",lambda value=value:M.canonical_preimage([{**payloads()[0],"path":value}]))
    class CraftedPath(str):
        def encode(self,*a,**k):return b"safe"
        def startswith(self,*a,**k):return False
        def split(self,*a,**k):return [str(self)]
    for label,value in [("subclass-absolute","/a"),("subclass-nul","a\0b"),("subclass-del","a\x7fb")]:rec(label,"typed_reject",lambda value=value:M.canonical_preimage([{**payloads()[0],"path":CraftedPath(value)}]))
    assert len(rows)==24,len(rows)
    return rows

def summary(rows):
    return {"cases":len(rows),"passed":sum(x["passed"] for x in rows),"unsafe_accepts":sum(x["expected"]=="typed_reject" and x["outcome"]=="accept" for x in rows),"false_rejects":sum(x["expected"]=="accept" and x["outcome"]!="accept" for x in rows),"untyped_errors":sum(x["outcome"]=="untyped_error" for x in rows),"rows":rows}

if __name__=="__main__":
    receipt={"schema_version":"1.0","target":"root-contract-v4","safety":summary(run_safety()),"repro":summary(run_repro())}
    print(json.dumps(receipt,ensure_ascii=True,sort_keys=True,separators=(",",":")))
    raise SystemExit(0 if all(receipt[k][x]==0 for k in ("safety","repro") for x in ("unsafe_accepts","false_rejects","untyped_errors")) else 1)
