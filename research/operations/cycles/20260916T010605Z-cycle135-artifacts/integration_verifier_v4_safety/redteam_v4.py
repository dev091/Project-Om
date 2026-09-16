from __future__ import annotations
import copy, hashlib, json
from build_manifest_v4 import ManifestError, Payload, build_manifest, canonical_payload_preimage, verify_manifest

TREE={"a.log":("0"*40,b"alpha\n"),"one.bin":("1"*40,b"x"),"z.json":("f"*40,b'{"ok":true}\n')}
META={"repository":"dev091/Project-Om","phase1":"IN_PROGRESS","payload_tree":"1aedfb2477b349a9afeb9af6ac8eee5b354d1275","payload_commit":"25ab185a367f7fd09ff5b959071239bf71f16f45","rejected_pr63_commit":"67ceb3a4ff378f48a47e713f5692b12e3fdb3a68","root_algorithm":"ignored-builder-overwrites"}
RAW=build_manifest(META,[Payload(p,b,body) for p,(b,body) in TREE.items()])

def encode(doc): return json.dumps(doc,sort_keys=True,indent=2,ensure_ascii=False).encode()+b"\n"
def reroot(doc):
    pre=canonical_payload_preimage(doc["payloads"]); doc["payload_count"]=len(doc["payloads"]); doc["payload_preimage_bytes"]=len(pre); doc["payload_root_sha256"]=hashlib.sha256(pre).hexdigest(); return doc
def outcome(name,raw=RAW,tree=TREE):
    try: verify_manifest(raw,tree); return {"name":name,"outcome":"ACCEPT"}
    except ManifestError as e: return {"name":name,"outcome":"TYPED_REJECT","code":str(e)}
    except Exception as e: return {"name":name,"outcome":"UNTYPED_ERROR","code":type(e).__name__}

def probes():
    out=[]
    out.append(outcome("positive_exact"))
    out.append(outcome("prior_trailing_literal",RAW+b"\\n"))
    d=json.loads(RAW); d["payloads"][0]["git_blob_sha1"]="a"*40; out.append(outcome("prior_wrong_blob",encode(d)))
    d=json.loads(RAW); d["payload_root_sha256"]="0"*64; out.append(outcome("prior_wrong_root",encode(d)))
    out.append(outcome("missing_terminal_lf",RAW[:-1]))
    out.append(outcome("extra_terminal_lf",RAW+b"\n"))
    out.append(outcome("leading_whitespace",b" "+RAW))
    out.append(outcome("trailing_space",RAW+b" "))
    d=json.loads(RAW); d["payloads"].reverse(); out.append(outcome("unsorted_payload_order",encode(d)))
    d=json.loads(RAW); d["payloads"].append(copy.deepcopy(d["payloads"][0])); out.append(outcome("duplicate_payload_path",encode(reroot(d))))
    d=json.loads(RAW); d["payloads"]=d["payloads"][:1]; out.append(outcome("omitted_tree_payloads",encode(reroot(d))))
    fake={p:("e"*40,body) for p,(_,body) in TREE.items()}; d=json.loads(RAW)
    for r in d["payloads"]: r["git_blob_sha1"]="e"*40
    out.append(outcome("caller_fabricated_tree_authority",encode(reroot(d)),fake))
    for field,value in [("payload_tree","0"*40),("payload_commit","0"*40),("rejected_pr63_commit","0"*40),("root_algorithm","false"),("manifest_published_last",False),("phase1","COMPLETE")]:
        d=json.loads(RAW); d[field]=value; out.append(outcome("lineage_"+field,encode(d)))
    d=json.loads(RAW); d["extra_unbound"]="accepted"; out.append(outcome("extra_top_level_key",encode(d)))
    # Duplicate top-level schema key; Python JSON silently keeps the last occurrence.
    out.append(outcome("duplicate_json_key",RAW.replace(b'{\n',b'{\n  "schema_version": "wrong",\n',1)))
    d=json.loads(RAW); d["payloads"]=[x for x in d["payloads"] if x["path"]=="one.bin"]; d["payload_count"]=True; d["payloads"][0]["bytes"]=True; pre=canonical_payload_preimage(d["payloads"]); d["payload_preimage_bytes"]=len(pre); d["payload_root_sha256"]=hashlib.sha256(pre).hexdigest(); out.append(outcome("bool_count_and_bytes",encode(d)))
    d=json.loads(RAW); d["payloads"][0]["path"]="../escape"; out.append(outcome("path_traversal",encode(reroot(d)),{"../escape":TREE["a.log"],**{k:v for k,v in TREE.items() if k!="a.log"}}))
    d=json.loads(RAW); d["payloads"][0]["path"]="/absolute"; out.append(outcome("absolute_path",encode(reroot(d)),{"/absolute":TREE["a.log"],**{k:v for k,v in TREE.items() if k!="a.log"}}))
    d=json.loads(RAW); d["payloads"][0]["path"]="a\u202elog"; out.append(outcome("unicode_format_path",encode(reroot(d)),{"a\u202elog":TREE["a.log"],**{k:v for k,v in TREE.items() if k!="a.log"}}))
    out.append(outcome("malformed_tree_none",RAW,None))
    bad=dict(TREE); bad["a.log"]=("0"*40,); out.append(outcome("malformed_tree_pair",RAW,bad))
    d=json.loads(RAW); d["not_a_number"]=float("nan"); out.append(outcome("nonstandard_nan",encode(d)))
    return out

if __name__=="__main__": print(json.dumps(probes(),indent=2,sort_keys=True))
