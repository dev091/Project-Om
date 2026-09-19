import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('reader', Path(__file__).parents[1] / 'tools/om_context_reader.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)

class ReaderTests(unittest.TestCase):
    def parse(self, raw):
        return r.validate_blob(raw, len(raw), r.blob_sha(raw))
    def error(self, code, fn, *args):
        with self.assertRaises(r.LookupFailure) as ctx:
            fn(*args)
        self.assertEqual(code, ctx.exception.code)
    def test_small(self):
        self.assertEqual(self.parse(b'{"a":1}'), {'a':1})
    def test_large(self):
        raw=json.dumps({'history':['x'*1000]*3500}).encode()
        self.assertGreater(len(raw),3_000_000)
        self.assertEqual(len(self.parse(raw)['history']),3500)
    def test_blank(self):
        self.error('BODY_UNAVAILABLE',r.validate_blob,b'',1,'a'*40)
    def test_truncated(self):
        self.error('BYTE_COUNT_MISMATCH',r.validate_blob,b'{}',3,r.blob_sha(b'{}'))
    def test_corrupt_same_size(self):
        self.error('GIT_BLOB_MISMATCH',r.validate_blob,b'{ }',3,r.blob_sha(b'{} '))
    def test_bad_hash(self):
        self.error('INVALID_BLOB_METADATA',r.validate_blob,b'{}',2,'bad')
    def test_bool_size(self):
        self.error('INVALID_BLOB_METADATA',r.validate_blob,b'{}',True,'a'*40)
    def test_utf8(self):
        self.error('INVALID_UTF8',self.parse,b'\xff')
    def test_duplicate(self):
        self.error('DUPLICATE_JSON_KEY',self.parse,b'{"a":1,"a":2}')
    def test_nested_duplicate(self):
        self.error('DUPLICATE_JSON_KEY',self.parse,b'{"v":{"a":1,"a":2}}')
    def test_suffix(self):
        self.error('INVALID_JSON',self.parse,b'{} trailing')
    def test_second_value(self):
        self.error('INVALID_JSON',self.parse,b'{}{}')
    def test_literal_backslash_n(self):
        self.error('INVALID_JSON',self.parse,b'{}\\n')
    def test_whitespace(self):
        self.assertEqual(self.parse(b'{}\n  '),{})
    def test_nan(self):
        self.error('NONFINITE_JSON_NUMBER',self.parse,b'{"a":NaN}')
    def test_inf(self):
        self.error('NONFINITE_JSON_NUMBER',self.parse,b'{"a":Infinity}')
    def test_overflow(self):
        self.error('NONFINITE_JSON_NUMBER',self.parse,b'{"a":1e999}')
    def test_root_array(self):
        self.error('STATE_OBJECT_REQUIRED',self.parse,b'[]')
    def test_ref(self):
        self.error('IMMUTABLE_COMMIT_REQUIRED',r.require_ref,'main')
    def test_traversal(self):
        self.error('INVALID_REPOSITORY_PATH',r.require_path,'a/../x')
    def test_pointer_escape(self):
        self.assertEqual(r.resolve_pointer({'a/b':{'~':[4]}},'/a~1b/~0/0'),4)
    def test_pointer_invalid_escape(self):
        self.error('INVALID_JSON_POINTER',r.resolve_pointer,{},'/a~2b')
    def test_pointer_missing(self):
        self.error('POINTER_NOT_FOUND',r.resolve_pointer,{},'/missing')
    def test_pointer_negative(self):
        self.error('POINTER_NOT_FOUND',r.resolve_pointer,{'a':[1]},'/a/-1')
    def test_page(self):
        q=r.bounded_query({'a':list(range(5))},'/a',2,2)
        self.assertEqual((q['value'],q['total'],q['next_offset'],q['partial']),([2,3],5,4,True))
    def test_page_bool(self):
        self.error('INVALID_PAGE',r.bounded_query,{},'',True,10)
    def test_page_end(self):
        self.error('OFFSET_OUT_OF_RANGE',r.bounded_query,{'a':[1]},'/a',2,1)
    def test_response_limit(self):
        self.error('RESPONSE_TOO_LARGE_USE_SMALLER_PAGE_OR_DEEPER_POINTER',r.bounded_query,{'x':'x'*20000},'/x')
    def test_summary_no_history_promotion(self):
        s=r.summary({'runs':[{'state':'running'}]*100,'status':'in progress'})
        self.assertNotIn('value',s['fields']['runs'])
        self.assertEqual(s['fields']['runs']['length'],100)
    def test_freshness(self):
        blobs={p:'b'*40 for p in r.STATE_PATHS}
        idx={'schema':'om-context-index/v1','repository':r.REPOSITORY,'source_commit':'a'*40,'all_passed':True,
             'sources':[{'path':p,'git_blob_sha':v,'integrity':'PASS','strict_json':'PASS'} for p,v in blobs.items()]}
        self.assertEqual(r.assert_fresh(idx,'a'*40,blobs),'SAME_COMMIT')
        self.assertEqual(r.assert_fresh(idx,'c'*40,blobs),'SAME_SOURCE_BLOBS_AT_NEW_COMMIT')
        blobs[r.STATE_PATHS[0]]='d'*40
        self.error('STALE_INDEX_REBUILD_REQUIRED',r.assert_fresh,idx,'c'*40,blobs)
    def test_missing_index_source(self):
        self.error('INCOMPLETE_SOURCE_SET',r.assert_fresh,{'schema':'om-context-index/v1','repository':r.REPOSITORY,'source_commit':'a'*40,'all_passed':True,'sources':[]},'a'*40,{})
    def test_unvalidated_index(self):
        self.error('INDEX_NOT_VALIDATED',r.assert_fresh,{'schema':'om-context-index/v1','repository':r.REPOSITORY,'source_commit':'a'*40,'all_passed':False},'a'*40,{})
    def test_git_end_to_end_and_symlink(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            def git(*args):
                return subprocess.check_output(['git','-C',td,*args],stderr=subprocess.DEVNULL).decode().strip()
            git('init','-q');git('config','user.name','Test');git('config','user.email','test@example.invalid')
            for p in r.STATE_PATHS:
                target=root/p;target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text('{"cycle_id":"test","history":[1,2,3]}\n')
            (root/'link').symlink_to(r.STATE_PATHS[0])
            git('add','.');git('commit','-qm','fixture')
            ref=git('rev-parse','HEAD')
            idx=r.audit(root,ref,root/'out')
            self.assertTrue(idx['all_passed'])
            self.assertEqual(len(idx['sources']),3)
            self.error('REGULAR_FILE_REQUIRED',r.read_state,root,ref,'link')
            self.error('SOURCE_MISSING',r.read_state,root,ref,'missing.json')
            # Exact Git data, not a modified worktree body.
            (root/r.STATE_PATHS[0]).write_text('corrupted')
            self.assertEqual(r.read_state(root,ref,r.STATE_PATHS[0])[0]['cycle_id'],'test')

if __name__=='__main__':unittest.main()
