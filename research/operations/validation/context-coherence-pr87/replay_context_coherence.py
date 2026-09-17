"""Replay a real published index through existing preflight with offline transport.

Not a live API execution and not an independent specialist review. Non-index
responses are explicit test fixtures; real source body integrity is a separate check.
"""
import base64
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

repo=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('preflight', repo/'tools/om_context_preflight.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
root='repos/'+m.REPOSITORY+'/'
main='9a6265a503dcaf2e56298927355859e9e8aa6b9c'
ops='90a242a77a324f2aa6253903db90da240037bdca'
head='294235acce6b89907b4dbf605a4e5ea5b94d7a9f'
new_raw=Path(sys.argv[3]).read_bytes()
new=json.loads(new_raw)
old=copy.deepcopy(new)
for entry in old['sources'][:2]:entry['source_commit']='574b024a72882ec08d78363d9345898c49fbebfe'
old_raw=(json.dumps(old,indent=2)+'\n').encode()
assert m.blob_sha(old_raw)=='be6f3b9888cd28dc3ddee79213bfe8ed61e97360', 'Published pre-fix bytes not reproduced'

def file_payload(raw):
 return {'type':'file','sha':m.blob_sha(raw),'size':len(raw),'encoding':'base64','content':base64.b64encode(raw).decode()}

def execute(index_raw, source_changed=False):
 data={root+'branches/main':{'commit':{'sha':main}},root+'branches/'+m.OPS:{'commit':{'sha':ops}},
       root+f'contents/README.md?ref={main}':file_payload(b'Offline project-read fixture\n'),
       root+f'contents/validation/phase1-status.md?ref={main}':file_payload(b'Offline phase-read fixture\n'),
       root+f'contents/CONTEXT-RECOVERY.md?ref={ops}':file_payload(b'Offline recovery-read fixture\n'),
       root+f'contents/{m.INDEX}?ref={ops}':file_payload(index_raw),
       root+f'contents/research/operations?ref={ops}':[{'type':'file','path':e['path'],'sha':e['git_blob_sha'],'size':e['bytes']} for e in new['sources']],
       root+'pulls/87':{'head':{'sha':head},'state':'open','draft':True,'merged':False},
       root+'pulls/87/reviews?per_page=100':[],root+f'actions/runs?head_sha={head}&per_page=20':{'total_count':0,'workflow_runs':[]}}
 if source_changed:data[root+f'contents/research/operations?ref={ops}'][-1]['sha']='f'*40
 return m.preflight(lambda endpoint:copy.deepcopy(data[endpoint]),87)

before=execute(old_raw); after=execute(new_raw); future=execute(new_raw,True)
assert before['lookup_status']=='PARTIAL_WITH_TYPED_ERRORS'
assert any(x['code']=='INVALID_INDEX' for x in before['errors'])
assert after['lookup_status']=='READABLE' and after['index']['status']=='CURRENT'
assert future['lookup_status']=='READABLE_STALE_INDEX_EXCLUDED'
for name,result in [('before',before),('after',after),('future-change',future)]:
 (out/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')
summary={'scope':'OFFLINE_REPLAY_OF_REAL_INDEX_WITH_EXPLICIT_TRANSPORT_FIXTURES',
 'preflight_module_git_blob':m.blob_sha((repo/'tools/om_context_preflight.py').read_bytes()),
 'published_prefix_index_blob':m.blob_sha(old_raw),'corrected_index_blob':m.blob_sha(new_raw),
 'checks':{'published_index_bytes_reproduced':True,'before_invalid_index':True,'after_readable':True,'future_source_change_detected':True},
 'live_api_preflight_executed':False,'independent_specialist_review':False}
(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
