"""Offline transport and snapshot tests. No external services or credentials."""
import base64
import copy
import importlib.util
import json
import pathlib
import subprocess
import unittest
from types import SimpleNamespace

MODULE_PATH = pathlib.Path(__file__).resolve().parents[1] / 'tools' / 'om_context_preflight.py'
spec = importlib.util.spec_from_file_location('om_context_preflight', MODULE_PATH)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
ROOT = 'repos/' + m.REPOSITORY + '/'
MAIN, OPS, HEAD, SNAPSHOT = '1' * 40, '2' * 40, '3' * 40, '4' * 40


def file_payload(text):
    raw = text.encode()
    return {'type': 'file', 'size': len(raw), 'sha': m.blob_sha(raw),
            'encoding': 'base64', 'content': base64.b64encode(raw).decode()}


def fixture():
    sources = [{'path': p, 'source_commit': SNAPSHOT, 'git_blob_sha': str(i + 5) * 40,
                'bytes': 2_000_000 + i} for i, p in enumerate(m.SOURCES)]
    index = {'schema': 'om-context-index/v1', 'repository': m.REPOSITORY,
             'source_commit': SNAPSHOT, 'sources': sources}
    responses = {
        ROOT + 'branches/main': {'commit': {'sha': MAIN}},
        ROOT + 'branches/' + m.OPS: {'commit': {'sha': OPS}},
        ROOT + f'contents/README.md?ref={MAIN}': file_payload('# Project OM\n'),
        ROOT + f'contents/validation/phase1-status.md?ref={MAIN}': file_payload('IN_PROGRESS\n'),
        ROOT + f'contents/CONTEXT-RECOVERY.md?ref={OPS}': file_payload('# Recovery\n'),
        ROOT + f'contents/{m.INDEX}?ref={OPS}': file_payload(json.dumps(index)),
        ROOT + f'contents/research/operations?ref={OPS}': [
            {'type': 'file', 'path': s['path'], 'sha': s['git_blob_sha'], 'size': s['bytes']} for s in sources],
        ROOT + 'pulls/81': {'head': {'sha': HEAD}, 'state': 'open', 'draft': True, 'merged': False},
        ROOT + 'pulls/81/reviews?per_page=100': [],
        ROOT + f'actions/runs?head_sha={HEAD}&per_page=20': {'total_count': 1, 'workflow_runs': [
            {'id': 123, 'name': 'CI', 'event': 'push', 'status': 'completed', 'conclusion': 'success', 'head_sha': HEAD}]},
    }
    return responses


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.data = fixture()
        self.calls = []

    def get(self, endpoint):
        self.calls.append(endpoint)
        return copy.deepcopy(self.data[endpoint])

    def test_readable_pins_documents_and_never_requests_ledger_bodies(self):
        result = m.preflight(self.get)
        self.assertEqual(result['lookup_status'], 'READABLE')
        self.assertEqual(result['index']['status'], 'CURRENT')
        self.assertEqual(result['large_ledger_bodies_read'], 0)
        self.assertEqual(len(result['documents']), 3)
        for path in m.SOURCES:
            self.assertFalse(any('contents/' + path in call for call in self.calls))
        self.assertLess(len(json.dumps(result).encode()), m.MAX_OUTPUT_BYTES)

    def test_stale_index_excluded_without_losing_live_context(self):
        self.data[ROOT + f'contents/research/operations?ref={OPS}'][0]['sha'] = 'a' * 40
        result = m.preflight(self.get)
        self.assertEqual(result['lookup_status'], 'READABLE_STALE_INDEX_EXCLUDED')
        self.assertEqual(result['index']['route'], 'PINNED_BLOB_READER_REQUIRED')
        self.assertEqual(len(result['documents']), 3)

    def test_small_empty_body_uses_verified_blob_once(self):
        endpoint = ROOT + f'contents/README.md?ref={MAIN}'
        item = self.data[endpoint]
        self.data[ROOT + 'git/blobs/' + item['sha']] = copy.deepcopy(item)
        item['encoding'], item['content'] = 'none', ''
        self.assertEqual(m.preflight(self.get)['lookup_status'], 'READABLE')
        self.assertEqual(sum('git/blobs/' in c for c in self.calls), 1)

    def test_incomplete_body_is_not_certified(self):
        self.data[ROOT + f'contents/README.md?ref={MAIN}']['content'] = 'YQ=='
        result = m.preflight(self.get)
        self.assertEqual(result['errors'][0]['code'], 'BODY_SIZE_MISMATCH')
        self.assertEqual(result['lookup_status'], 'PARTIAL_WITH_TYPED_ERRORS')

    def test_same_size_wrong_hash_is_rejected(self):
        self.data[ROOT + f'contents/README.md?ref={MAIN}']['sha'] = '0' * 40
        self.assertEqual(m.preflight(self.get)['errors'][0]['code'], 'BODY_HASH_MISMATCH')

    def test_missing_source_metadata_is_unknown_not_current(self):
        self.data[ROOT + f'contents/research/operations?ref={OPS}'].pop()
        result = m.preflight(self.get)
        self.assertIsNone(result['index'])
        self.assertEqual(result['errors'][0]['code'], 'SOURCE_METADATA_UNAVAILABLE')

    def test_duplicate_directory_metadata_rejected(self):
        listing = self.data[ROOT + f'contents/research/operations?ref={OPS}']
        listing.append(copy.deepcopy(listing[0]))
        self.assertEqual(m.preflight(self.get)['errors'][0]['code'], 'DUPLICATE_DIRECTORY_ENTRY')

    def test_incomplete_index_rejected(self):
        endpoint = ROOT + f'contents/{m.INDEX}?ref={OPS}'
        index = json.loads(base64.b64decode(self.data[endpoint]['content']))
        index['sources'].pop()
        self.data[endpoint] = file_payload(json.dumps(index))
        self.assertEqual(m.preflight(self.get)['errors'][0]['code'], 'INCOMPLETE_INDEX')

    def test_old_head_ci_and_reviews_do_not_apply(self):
        self.data[ROOT + f'actions/runs?head_sha={HEAD}&per_page=20']['workflow_runs'][0]['head_sha'] = 'a' * 40
        self.data[ROOT + 'pulls/81/reviews?per_page=100'] = [{'state': 'APPROVED', 'commit_id': 'b' * 40}]
        pr = m.preflight(self.get)['pull_request']
        self.assertEqual(pr['exact_head_runs'], [])
        self.assertEqual(pr['exact_head_review_states'], [])
        self.assertEqual(pr['independent_safety_metrology_acceptance'], 'NOT_INFERRED_FROM_CI_OR_GENERIC_REVIEWS')

    def test_pagination_not_silently_complete(self):
        self.data[ROOT + 'pulls/81/reviews?per_page=100'] = [{'state': 'COMMENTED', 'commit_id': HEAD}] * 100
        self.data[ROOT + f'actions/runs?head_sha={HEAD}&per_page=20']['total_count'] = 25
        pr = m.preflight(self.get)['pull_request']
        self.assertFalse(pr['reviews_page_complete'])
        self.assertFalse(pr['ci_page_complete'])

    def test_main_moves_during_read_not_current(self):
        endpoint = ROOT + 'branches/main'
        def moving_get(path):
            result = self.get(path)
            if path == endpoint and self.calls.count(path) > 1:
                result['commit']['sha'] = 'e' * 40
            return result
        self.assertEqual(m.preflight(moving_get)['lookup_status'], 'SNAPSHOT_ONLY_RETRY_REQUIRED')

    def test_pr_moves_during_read_not_current(self):
        endpoint = ROOT + 'pulls/81'
        def moving_get(path):
            result = self.get(path)
            if path == endpoint and self.calls.count(path) > 1:
                result['head']['sha'] = 'e' * 40
            return result
        self.assertEqual(m.preflight(moving_get)['lookup_status'], 'SNAPSHOT_ONLY_RETRY_REQUIRED')

    def test_invalid_ref_blocks_before_documents(self):
        self.data[ROOT + 'branches/main']['commit']['sha'] = 'main'
        result = m.preflight(self.get)
        self.assertEqual(result['lookup_status'], 'BLOCKED')
        self.assertFalse(any('contents/' in call for call in self.calls))

    def test_invalid_pr(self):
        with self.assertRaises(m.ReadError):
            m.preflight(self.get, 0)

    def test_large_document_not_downloaded_via_blob(self):
        self.data[ROOT + f'contents/README.md?ref={MAIN}']['size'] = m.MAX_DOCUMENT_BYTES + 1
        result = m.preflight(self.get)
        self.assertEqual(result['errors'][0]['code'], 'DOCUMENT_TOO_LARGE_USE_BLOB_READER')
        self.assertFalse(any('git/blobs/' in call for call in self.calls))

    def test_strict_json_duplicates_and_nonfinite(self):
        for text in ('{"key": 1, "key": 2}', '{"n": NaN}', '{} trailing'):
            with self.subTest(text=text), self.assertRaises(m.ReadError):
                m.strict_json(text, 'test')

    def test_invalid_encoding_not_accepted(self):
        self.data[ROOT + f'contents/README.md?ref={MAIN}']['encoding'] = 'utf-8'
        self.assertEqual(m.preflight(self.get)['errors'][0]['code'], 'UNSUPPORTED_BODY_ENCODING')

    def test_fallback_wrong_identity_not_accepted(self):
        endpoint = ROOT + f'contents/README.md?ref={MAIN}'
        item = self.data[endpoint]
        self.data[ROOT + 'git/blobs/' + item['sha']] = dict(item, sha='f' * 40)
        item['content'] = ''
        self.assertEqual(m.preflight(self.get)['errors'][0]['code'], 'BLOB_IDENTITY_MISMATCH')


class TransportTests(unittest.TestCase):
    def test_auth_and_404_are_not_retried(self):
        for message, code in [('HTTP 401', 'AUTH_REQUIRED'), ('HTTP 403', 'ACCESS_DENIED'),
                              ('HTTP 404', 'NOT_FOUND_OR_NOT_AUTHORIZED'), ('HTTP 429', 'RATE_LIMITED')]:
            with self.subTest(message=message):
                calls = []
                def run(*args, **kwargs):
                    calls.append(args)
                    return SimpleNamespace(returncode=1, stdout='', stderr=message)
                with self.assertRaises(m.ReadError) as err:
                    m.GitHubReadOnly(run, lambda _: None)(ROOT + 'branches/main')
                self.assertEqual(err.exception.code, code)
                self.assertEqual(len(calls), 1)

    def test_transient_retry_is_bounded(self):
        calls = []
        def run(*args, **kwargs):
            calls.append(args)
            return SimpleNamespace(returncode=1, stdout='', stderr='HTTP 503')
        with self.assertRaises(m.ReadError) as err:
            m.GitHubReadOnly(run, lambda _: None)(ROOT + 'branches/main')
        self.assertEqual(len(calls), 2)
        self.assertEqual(err.exception.code, 'TRANSIENT_HTTP_ERROR')

    def test_transient_recovery_uses_get_only(self):
        calls = []
        def run(command, **kwargs):
            calls.append(command)
            return SimpleNamespace(returncode=1 if len(calls) == 1 else 0,
                                   stdout='{}', stderr='HTTP 502')
        self.assertEqual(m.GitHubReadOnly(run, lambda _: None)(ROOT + 'branches/main'), {})
        self.assertTrue(all(c[c.index('--method') + 1] == 'GET' for c in calls))
        self.assertTrue(all(c[c.index('--hostname') + 1] == 'github.com' for c in calls))

    def test_missing_cli_not_retried(self):
        calls = []
        def run(*args, **kwargs):
            calls.append(args)
            raise FileNotFoundError()
        with self.assertRaises(m.ReadError) as err:
            m.GitHubReadOnly(run)(ROOT + 'branches/main')
        self.assertEqual(err.exception.code, 'CLI_UNAVAILABLE')
        self.assertEqual(len(calls), 1)

    def test_timeout_bounded(self):
        calls = []
        def run(command, **kwargs):
            calls.append(command)
            raise subprocess.TimeoutExpired(command, kwargs['timeout'])
        with self.assertRaises(m.ReadError) as err:
            m.GitHubReadOnly(run, lambda _: None)(ROOT + 'branches/main')
        self.assertEqual(len(calls), 2)
        self.assertEqual(err.exception.code, 'TIMEOUT')

    def test_wrong_repository_never_called(self):
        with self.assertRaises(m.ReadError) as err:
            m.GitHubReadOnly(lambda *a, **k: self.fail('must not call'))('repos/other/repo/branches/main')
        self.assertEqual(err.exception.code, 'UNEXPECTED_REPOSITORY')


if __name__ == '__main__':
    unittest.main()
