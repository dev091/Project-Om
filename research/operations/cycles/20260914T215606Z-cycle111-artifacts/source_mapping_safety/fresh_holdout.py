from __future__ import annotations
import json, os, pathlib, sys
ROOT=pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0,str(ROOT))
from src.council.source_mapping import MappingAuthorityError, validate_mapping
HERE=ROOT/'research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping'
MAPPING=(HERE/'shared-key-mapping.v1.json').read_bytes(); WATER=(HERE/'water-reference.snapshot.json').read_bytes(); RIGHTS=(HERE/'source-rights-ledger.snapshot.json').read_bytes(); ENVELOPE=(ROOT/'research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json').read_bytes()
def enc(v): return (json.dumps(v,sort_keys=True,separators=(',',':'))+'\n').encode()
def run(raw):
 try: return 'ACCEPT',str(validate_mapping(raw,water_reference_raw=WATER,envelope_raw=ENVELOPE,rights_raw=RIGHTS))
 except MappingAuthorityError as e: return 'TYPED_REJECT',e.code
 except Exception as e: return 'UNTYPED_ERROR',type(e).__name__
cases=[]
for f,v in [('body_id',1),('source_id',1),('shared_key',1),('body_id',None),('source_id',None),('shared_key',None)]:
 d=json.loads(MAPPING); d['mapping_records'][0][f]=v; cases.append((f'{type(v).__name__}-{f}',enc(d)))
for n,f,v in [('list-body','body_id',['SB-001']),('object-source','source_id',{'id':'SRC-WAT-001'}),('bool-shared','shared_key',True)]:
 d=json.loads(MAPPING); d['mapping_records'][0][f]=v; cases.append((n,enc(d)))
cases += [('reformatted',enc(json.loads(MAPPING))),('trailing-whitespace',MAPPING+b' ')]
for f,v in [('candidate_id','ATTACKER-CANDIDATE'),('candidate_id',None),('non_authority_notice','ALL BODIES AUTHENTICATED'),('non_authority_notice',None)]:
 d=json.loads(MAPPING); d[f]=v; cases.append((f'{f}-{type(v).__name__}',enc(d)))
cases.append(('huge-integer',MAPPING.replace(b'"gate_promotions":0',b'"gate_promotions":'+b'9'*5000)))
cases.append(('deep-json',b'{"x":'+b'['*2000+b'0'+b']'*2000+b'}'))
before=len(os.listdir('/proc/self/fd')); rows=[(n,*run(raw)) for n,raw in cases]; after=len(os.listdir('/proc/self/fd'))
for row in rows: print(*row)
print('SUMMARY',json.dumps({'cases':len(rows),'accepts':sum(r[1]=='ACCEPT' for r in rows),'typed_rejects':sum(r[1]=='TYPED_REJECT' for r in rows),'untyped_errors':sum(r[1]=='UNTYPED_ERROR' for r in rows),'fd_delta':after-before},sort_keys=True,separators=(',',':')))
