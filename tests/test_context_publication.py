"""Offline publication-coherence tests; no new scientific or service evidence."""
from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from tools import om_context_reader as reader
from tools.validate_context_publication import PublicationError, validate_bundle

SNAPSHOT = 'e' * 40


class ContextPublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'sources').mkdir()
        self.index = {'schema': 'om-context-index/v1', 'repository': reader.REPOSITORY,
                      'source_commit': SNAPSHOT, 'all_passed': True, 'sources': []}
        for path in reader.STATE_PATHS:
            name = Path(path).name
            obj = {'council': 'fixture only', 'tasks': [], 'updated_at': 'fixture'}
            raw = reader.encode_bounded(obj)
            receipt = {'path': path, 'source_commit': SNAPSHOT,
                       'git_blob_sha': reader.blob_sha(raw), 'bytes': len(raw),
                       'sha256': hashlib.sha256(raw).hexdigest(),
                       'integrity': 'PASS', 'strict_json': 'PASS'}
            entry = {**receipt, 'summary_file': name + '.summary.json'}
            self.index['sources'].append(entry)
            (self.root / 'sources' / name).write_bytes(raw)
            (self.root / entry['summary_file']).write_bytes(
                reader.encode_bounded({**receipt, **reader.summary(obj)}))
        self.save()

    def save(self):
        (self.root / 'index.json').write_bytes(reader.encode_bounded(self.index))

    def reject(self, code):
        with self.assertRaises(PublicationError) as caught:
            validate_bundle(self.root, SNAPSHOT)
        self.assertEqual(code, caught.exception.code)

    def test_valid_bundle_does_not_claim_release_or_live_freshness(self):
        result = validate_bundle(self.root, SNAPSHOT)
        self.assertEqual('PASS_BUNDLE_CONSISTENCY', result['status'])
        self.assertEqual(3, result['source_files'])
        self.assertFalse(result['phase1_certified'])
        self.assertFalse(result['live_branch_freshness_verified_by_this_command'])
        self.assertFalse(result['git_commit_path_binding_verified_by_this_command'])

    def test_mixed_snapshot_index_rejects_even_when_hashes_match(self):
        self.index['sources'][0]['source_commit'] = '5' * 40
        self.save(); self.reject('PUBLICATION_SNAPSHOT_MISMATCH')

    def test_wrong_top_snapshot_rejects(self):
        self.index['source_commit'] = 'a' * 40
        self.save(); self.reject('PUBLICATION_SNAPSHOT_MISMATCH')

    def test_unvalidated_index_rejects(self):
        self.index['all_passed'] = False
        self.save(); self.reject('INDEX_NOT_VALIDATED')

    def test_unvalidated_source_rejects(self):
        self.index['sources'][0]['integrity'] = 'UNVERIFIED'
        self.save(); self.reject('SOURCE_NOT_VALIDATED')

    def test_duplicate_source_rejects(self):
        self.index['sources'][1] = copy.deepcopy(self.index['sources'][0])
        self.save(); self.reject('INCOMPLETE_OR_DUPLICATE_SOURCE_SET')

    def test_missing_source_rejects(self):
        self.index['sources'].pop()
        self.save(); self.reject('INCOMPLETE_SOURCE_SET')

    def test_summary_filename_cannot_select_another_file(self):
        self.index['sources'][0]['summary_file'] = 'other.json'
        self.save(); self.reject('SUMMARY_PATH_MISMATCH')

    def test_missing_body_rejects(self):
        (self.root / 'sources/execution-state.json').unlink()
        self.reject('BUNDLE_FILE_UNAVAILABLE')

    def test_wrong_size_rejects(self):
        self.index['sources'][0]['bytes'] += 1
        self.save(); self.reject('BYTE_COUNT_MISMATCH')

    def test_wrong_git_hash_rejects(self):
        self.index['sources'][0]['git_blob_sha'] = 'a' * 40
        self.save(); self.reject('GIT_BLOB_MISMATCH')

    def test_wrong_sha256_rejects(self):
        self.index['sources'][0]['sha256'] = '0' * 64
        self.save(); self.reject('SOURCE_SHA256_MISMATCH')

    def test_missing_sha256_rejects(self):
        del self.index['sources'][0]['sha256']
        self.save(); self.reject('INVALID_SOURCE_DIGEST')

    def test_summary_old_snapshot_rejects(self):
        path = self.root / self.index['sources'][0]['summary_file']
        obj = json.loads(path.read_bytes()); obj['source_commit'] = '5' * 40
        path.write_bytes(reader.encode_bounded(obj))
        self.reject('SUMMARY_CONTENT_MISMATCH')

    def test_summary_invented_count_rejects(self):
        path = self.root / self.index['sources'][0]['summary_file']
        obj = json.loads(path.read_bytes()); obj['fields']['tasks']['length'] = 99
        path.write_bytes(reader.encode_bounded(obj))
        self.reject('SUMMARY_CONTENT_MISMATCH')

    def test_summary_noncanonical_encoding_rejects(self):
        path = self.root / self.index['sources'][0]['summary_file']
        path.write_bytes(path.read_bytes().rstrip(b'\n'))
        self.reject('SUMMARY_ENCODING_MISMATCH')

    def test_summary_symlink_rejects(self):
        path = self.root / self.index['sources'][0]['summary_file']
        original = path.read_bytes(); path.unlink()
        target = self.root / 'copy.json'; target.write_bytes(original)
        path.symlink_to(target)
        self.reject('BUNDLE_SYMLINK_REJECTED')

    def test_branch_name_not_immutable_snapshot(self):
        with self.assertRaises(PublicationError) as caught:
            validate_bundle(self.root, 'main')
        self.assertEqual('IMMUTABLE_COMMIT_REQUIRED', caught.exception.code)

    def test_validation_never_changes_input_files(self):
        before = {str(p.relative_to(self.root)): p.read_bytes()
                  for p in self.root.rglob('*') if p.is_file()}
        validate_bundle(self.root, SNAPSHOT)
        after = {str(p.relative_to(self.root)): p.read_bytes()
                 for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(before, after)


if __name__ == '__main__':
    unittest.main()
