"""Closed digital route: fields, repeatability, negative controls and no promotion."""
from copy import deepcopy
from decimal import getcontext
from hashlib import sha256
import json
import os
from pathlib import Path
import py_compile
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from src.brahma import phase1_benchmark as benchmark_module
from src.brahma.core import BrahmaEngine
from src.brahma.schemas import BrahmaResearchRequest
from src.brahma.phase1_benchmark import (
    _execution_metadata, build, encode, parse_request, trusted_checkout_revision,
    validate_authoritative_launch_receipt, validate_candidate_run,
    REQUEST, REFERENCE,
)
from src.mahesh.core import GovernanceDecision, SafetyDecision
from src.vishnu.core import VishnuEngine
from src.vishnu.water_accounting import verify_reference_accounting
from src.simulation.water_reference import evaluate, load_manifest

REV = trusted_checkout_revision()


class Phase1BenchmarkRouteTests(unittest.TestCase):
    def setUp(self):
        self.raw = REQUEST.read_bytes()
        self.doc = json.loads(self.raw)

    def test_canonical_route_returns_complete_bounded_blueprint(self):
        run = BrahmaEngine(REV).plan_benchmark(self.raw)
        bp = run['blueprint']
        self.assertEqual(8, len(bp['decomposition_graph']))
        self.assertEqual(1, len(bp['pathways']))
        self.assertTrue(run['verification']['passed'])
        self.assertFalse(run['verification']['scientific_acceptance'])
        self.assertEqual('NOT_GRANTED', run['gates']['vishnu_acceptance'])
        self.assertEqual('0/4', run['gates']['source_bodies_authenticated'])
        self.assertEqual('SPECULATIVE', bp['evidence_state'])
        self.assertIsNone(bp['pathways'][0]['estimated_energy_j'])
        self.assertEqual([], bp['pathways'][0]['equipment'])

    def test_all_graph_links_resolve(self):
        run = build(self.raw, code_revision=REV)
        b = run['blueprint']; previous = None
        ids = {'claim_ids': {x['claim_id'] for x in run['claim_ledger']},
               'source_ids': {x['source_id'] for x in run['source_ledger']},
               'assumption_ids': {x['assumption_id'] for x in b['assumptions']},
               'contradiction_ids': {x['contradiction_id'] for x in b['contradictions']}}
        for node in b['decomposition_graph']:
            self.assertEqual(previous, node['parent_id']); previous = node['node_id']
            for key, target in ids.items():
                self.assertTrue(node['properties'][key])
                self.assertTrue(set(node['properties'][key]) <= target)
        for claim in run['claim_ledger']:
            self.assertTrue(set(claim['source_ids']) <= ids['source_ids'])

    def test_repeat_runs_are_byte_identical(self):
        self.assertEqual(encode(build(self.raw, code_revision=REV)),
                         encode(build(self.raw, code_revision=REV)))

    def test_run_and_blueprint_hashes_recompute(self):
        run = build(self.raw, code_revision=REV)
        digest = run.pop('run_sha256')
        self.assertEqual(digest, sha256(encode(run)).hexdigest())
        blueprint = run.pop('blueprint')
        fingerprint = blueprint.pop('provenance_fingerprint')
        self.assertEqual(fingerprint, sha256(encode({'run': run, 'blueprint': blueprint})).hexdigest())

    def test_pinned_request_and_trusted_checkout_revision_are_required(self):
        build(self.raw, code_revision=REV)
        self.doc['request_id'] = 'REQ:WAT:DIFFERENT:v1'
        with self.assertRaisesRegex(ValueError, 'PINNED_REQUEST_BYTES_REQUIRED'):
            build(encode(self.doc), code_revision=REV)
        with self.assertRaisesRegex(ValueError, 'CODE_REVISION_NOT_TRUSTED_CHECKOUT'):
            build(self.raw, code_revision='c' * 40)

    def test_untracked_checkout_cannot_mint_revision_or_build(self):
        with tempfile.TemporaryDirectory() as parent:
            checkout = Path(parent) / 'isolated-checkout'
            subprocess.run(
                ['git', '-C', str(REQUEST.parents[1]), 'worktree', 'add',
                 '--detach', str(checkout), 'HEAD'],
                check=True, capture_output=True, timeout=60)
            try:
                untracked = checkout / 'nested' / 'untracked-authority-gap.txt'
                untracked.parent.mkdir()
                untracked.write_text('not repository authority\n', encoding='utf-8')
                status = subprocess.check_output(
                    ['git', '-C', str(checkout), 'status', '--porcelain=v1',
                     '--untracked-files=all'], text=True, timeout=10)
                self.assertEqual('?? nested/untracked-authority-gap.txt\n', status)
                with patch('src.brahma.phase1_benchmark.ROOT', checkout):
                    with self.assertRaisesRegex(ValueError, 'TRUSTED_CHECKOUT_DIRTY'):
                        trusted_checkout_revision()
                    with self.assertRaisesRegex(ValueError, 'TRUSTED_CHECKOUT_DIRTY'):
                        build(self.raw, code_revision=REV)
            finally:
                subprocess.run(
                    ['git', '-C', str(REQUEST.parents[1]), 'worktree', 'remove',
                     '--force', str(checkout)],
                    check=True, capture_output=True, timeout=60)

    def test_authoritative_launcher_rejects_ignored_altered_bytecode(self):
        root = REQUEST.parents[1]
        launcher = Path('tools/run_phase1_benchmark.py')
        with tempfile.TemporaryDirectory() as parent:
            checkout = Path(parent) / 'isolated-checkout'
            subprocess.run(
                ['git', '-C', str(root), 'worktree', 'add', '--detach',
                 str(checkout), 'HEAD'], check=True, capture_output=True,
                timeout=60)
            try:
                command = [sys.executable, '-I', str(checkout / launcher)]
                clean = subprocess.run(command, cwd=checkout, check=True,
                                       capture_output=True, text=True, timeout=60)
                baseline = json.loads(clean.stdout)
                self.assertEqual('NOT_ACCEPTED', baseline['gates']['acceptance_state'])

                source = checkout / 'src/brahma/phase1_benchmark.py'
                original = source.read_bytes()
                altered = original.replace(b"'NOT_ACCEPTED'", b"'CACHE_MARKER'")
                self.assertNotEqual(original, altered)
                self.assertEqual(len(original), len(altered))
                stamp = 1_700_000_000
                source.write_bytes(altered)
                os.utime(source, (stamp, stamp))
                cache = source.parent / '__pycache__' / (
                    source.stem + '.' + sys.implementation.cache_tag + '.pyc')
                cache.parent.mkdir(parents=True, exist_ok=True)
                py_compile.compile(
                    str(source), cfile=str(cache), doraise=True,
                    invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP)
                source.write_bytes(original)
                os.utime(source, (stamp, stamp))

                status = subprocess.check_output(
                    ['git', '-C', str(checkout), 'status', '--porcelain=v1',
                     '--untracked-files=all'], text=True, timeout=10)
                self.assertIn('?? src/brahma/__pycache__/', status)
                unignored = subprocess.run(command, cwd=checkout, check=False,
                                           capture_output=True, text=True, timeout=60)
                self.assertEqual(2, unignored.returncode)
                self.assertIn('REPOSITORY_BYTECODE_PRESENT', unignored.stderr)

                exclude = Path(parent) / 'exclude'
                exclude.write_text('__pycache__/\n*.py[cod]\n', encoding='utf-8')
                ignored_env = dict(os.environ)
                ignored_env.update({
                    'GIT_CONFIG_COUNT': '1',
                    'GIT_CONFIG_KEY_0': 'core.excludesFile',
                    'GIT_CONFIG_VALUE_0': str(exclude),
                })
                ignored_status = subprocess.check_output(
                    ['git', '-C', str(checkout), 'status', '--porcelain=v1',
                     '--untracked-files=all'], text=True, timeout=10,
                    env=ignored_env)
                self.assertEqual('', ignored_status)
                ignored = subprocess.run(command, cwd=checkout, check=False,
                                         capture_output=True, text=True, timeout=60,
                                         env=ignored_env)
                self.assertEqual(2, ignored.returncode)
                self.assertIn('REPOSITORY_BYTECODE_PRESENT', ignored.stderr)

                shutil.rmtree(cache.parent)
                nested_pyo = checkout / 'nested/cache.pyo'
                nested_pyo.parent.mkdir()
                nested_pyo.write_bytes(b'benign-cache-marker')
                pyo = subprocess.run(command, cwd=checkout, check=False,
                                     capture_output=True, text=True, timeout=60)
                self.assertEqual(2, pyo.returncode)
                self.assertIn('REPOSITORY_BYTECODE_PRESENT:nested/cache.pyo', pyo.stderr)
                nested_pyo.unlink()
                nested_pyo.parent.rmdir()

                replay = subprocess.run(command, cwd=checkout, check=True,
                                        capture_output=True, text=True, timeout=60)
                self.assertEqual(clean.stdout, replay.stdout)
            finally:
                subprocess.run(
                    ['git', '-C', str(root), 'worktree', 'remove', '--force',
                     str(checkout)], check=True, capture_output=True, timeout=60)

    def test_direct_library_metadata_cannot_authenticate_execution(self):
        run = build(self.raw, code_revision=REV)
        metadata = run['execution_metadata']
        self.assertNotIn('launch_receipt', run)
        self.assertNotIn('authority', metadata)
        self.assertEqual('NONE_OUTPUT_CANNOT_AUTHENTICATE_PROCESS',
                         metadata['authentication'])
        self.assertEqual('DIRECT_LIBRARY_REPORTED', metadata['reported_mode'])
        self.assertFalse(metadata['reported_mode_is_authoritative'])
        self.assertTrue(metadata['external_acceptance_required'])
        self.assertEqual('NOT_PROVEN', metadata['reported_cache_policy'])
        with self.assertRaisesRegex(ValueError,
                                    'OUTPUT_CONTAINED_PROVENANCE_NOT_AUTHORITY'):
            validate_authoritative_launch_receipt(run)

    def test_cycle172_global_injection_and_reseal_cannot_mint_authority(self):
        forged = build(self.raw, code_revision=REV)
        forged.pop('run_sha256')
        forged['execution_metadata'] = _execution_metadata(
            REV, 'ISOLATED_LAUNCHER_REPORTED')
        blueprint = forged.pop('blueprint')
        blueprint.pop('provenance_fingerprint')
        blueprint['provenance_fingerprint'] = sha256(encode({
            'run': forged, 'blueprint': blueprint})).hexdigest()
        forged['blueprint'] = blueprint
        forged['run_sha256'] = sha256(encode(forged)).hexdigest()

        # A resealed mode mutation is not the complete canonical run.
        with self.assertRaisesRegex(ValueError, 'COMPLETE_CANONICAL_RUN_MISMATCH'):
            validate_candidate_run(forged)

        # Reproduce Cycle 172's exact mutable-global route.  The reported mode
        # may change, but the output has no authority field and the legacy
        # authoritative boundary still fails closed.
        injected_metadata = _execution_metadata(
            REV, 'ISOLATED_LAUNCHER_REPORTED')
        with patch.dict(benchmark_module.__dict__, {
                '_PROJECT_OM_EXECUTION_METADATA': injected_metadata}):
            forged = build(self.raw, code_revision=REV)
        metadata = forged['execution_metadata']
        self.assertNotIn('authority', metadata)
        self.assertFalse(metadata['reported_mode_is_authoritative'])
        self.assertEqual('NONE_OUTPUT_CANNOT_AUTHENTICATE_PROCESS',
                         metadata['authentication'])
        with self.assertRaisesRegex(ValueError,
                                    'OUTPUT_CONTAINED_PROVENANCE_NOT_AUTHORITY'):
            validate_authoritative_launch_receipt(forged)

        legacy = deepcopy(forged)
        legacy['launch_receipt'] = {
            'schema': 'om-phase1-launch-receipt/v1',
            'authority': 'AUTHORITATIVE_LAUNCHER',
        }
        legacy.pop('run_sha256')
        legacy_blueprint = legacy.pop('blueprint')
        legacy_blueprint.pop('provenance_fingerprint')
        legacy_blueprint['provenance_fingerprint'] = sha256(encode({
            'run': legacy, 'blueprint': legacy_blueprint})).hexdigest()
        legacy['blueprint'] = legacy_blueprint
        legacy['run_sha256'] = sha256(encode(legacy)).hexdigest()
        with self.assertRaisesRegex(ValueError, 'LEGACY_OUTPUT_AUTHORITY_FORBIDDEN'):
            validate_candidate_run(legacy)

    def test_launcher_metadata_handoff_and_path_substitution(self):
        root = REQUEST.parents[1]
        launcher = Path('tools/run_phase1_benchmark.py')
        with tempfile.TemporaryDirectory() as parent:
            checkout = Path(parent) / 'isolated-checkout'
            subprocess.run(
                ['git', '-C', str(root), 'worktree', 'add', '--detach',
                 str(checkout), 'HEAD'], check=True, capture_output=True,
                timeout=60)
            try:
                fake_bin = Path(parent) / 'fake-bin'
                fake_bin.mkdir()
                marker = Path(parent) / 'fake-git-used'
                fake_git = fake_bin / 'git'
                fake_git.write_text(
                    '#!/bin/sh\necho used > "' + str(marker) + '"\n'
                    'echo 0000000000000000000000000000000000000000\n',
                    encoding='utf-8')
                fake_git.chmod(0o755)
                env = dict(os.environ)
                env['PATH'] = str(fake_bin)
                command = [sys.executable, '-I', str(checkout / launcher)]
                first = subprocess.run(command, cwd=checkout, env=env, check=True,
                                       capture_output=True, text=True, timeout=60)
                second = subprocess.run(command, cwd=checkout, env=env, check=True,
                                        capture_output=True, text=True, timeout=60)
                self.assertFalse(marker.exists())
                self.assertEqual(first.stdout, second.stdout)
                run = json.loads(first.stdout)
                metadata = run['execution_metadata']
                self.assertNotIn('launch_receipt', run)
                self.assertNotIn('authority', metadata)
                self.assertEqual('NONE_OUTPUT_CANNOT_AUTHENTICATE_PROCESS',
                                 metadata['authentication'])
                self.assertEqual('ISOLATED_LAUNCHER_REPORTED',
                                 metadata['reported_mode'])
                self.assertFalse(metadata['reported_mode_is_authoritative'])
                self.assertTrue(metadata['external_acceptance_required'])
                self.assertEqual(run['declared_code_revision'],
                                 metadata['declared_code_revision'])
                body = dict(metadata)
                digest = body.pop('metadata_sha256')
                self.assertEqual(digest, sha256(encode(body)).hexdigest())
                with self.assertRaisesRegex(
                        ValueError, 'OUTPUT_CONTAINED_PROVENANCE_NOT_AUTHORITY'):
                    validate_authoritative_launch_receipt(run)

                # Cycle 171's public child selector no longer exists. A caller
                # cannot point the launcher at a populated external cache.
                populated = Path(parent) / 'caller-cache'
                populated.mkdir()
                (populated / 'attacker.pyc').write_bytes(b'caller supplied')
                direct = subprocess.run(
                    command + ['--cache-isolated-child', str(populated)],
                    cwd=checkout, env=env, check=False, capture_output=True,
                    text=True, timeout=60)
                self.assertNotEqual(0, direct.returncode)
                self.assertNotIn('CACHE_MARKER', direct.stdout)

                # Even a same-user emulation of the private descriptor protocol
                # cannot supply a pre-populated repository cache namespace.
                cache = Path(parent) / 'protocol-cache'
                injected = cache.joinpath(*checkout.resolve().parts[1:]) / (
                    'src/brahma/__pycache__/phase1_benchmark.pyc')
                injected.parent.mkdir(parents=True)
                injected.write_bytes(b'caller populated cache')
                channel, inherited = socket.socketpair()
                try:
                    try:
                        saved = os.dup(198)
                    except OSError:
                        saved = None
                    os.dup2(inherited.fileno(), 198, inheritable=True)
                    try:
                        attacked = subprocess.Popen(
                            [sys.executable, '-I', '-X',
                             'pycache_prefix=' + str(cache), str(checkout / launcher)],
                            cwd=checkout, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            pass_fds=(198,))
                    finally:
                        if saved is None:
                            os.close(198)
                        else:
                            os.dup2(saved, 198, inheritable=True)
                            os.close(saved)
                    trusted_git = shutil.which('git', path=os.defpath)
                    self.assertIsNotNone(trusted_git)
                    revision = subprocess.check_output(
                        [trusted_git, '-C', str(checkout), 'rev-parse', 'HEAD'],
                        text=True).strip()
                    tree = subprocess.check_output(
                        [trusted_git, '-C', str(checkout), 'rev-parse',
                         'HEAD^{tree}'], text=True).strip()
                    message = encode({'cache': str(cache), 'challenge': '11' * 32,
                                      'revision': revision, 'tree': tree})
                    channel.sendall(struct.pack('!I', len(message)) + message)
                    _stdout, attack_error = attacked.communicate(timeout=60)
                    self.assertEqual(2, attacked.returncode)
                    self.assertIn('REPOSITORY_CACHE_NAMESPACE_NOT_FRESH',
                                  attack_error.decode())
                finally:
                    channel.close()
                    inherited.close()
            finally:
                subprocess.run(
                    ['git', '-C', str(root), 'worktree', 'remove', '--force',
                     str(checkout)], check=True, capture_output=True, timeout=60)

    def test_unknowns_and_missing_sources_remain_explicit(self):
        run = build(self.raw, code_revision=REV)
        self.assertFalse(any(s['publisher_body_authenticated'] for s in run['source_ledger']))
        self.assertEqual('OPEN', run['blueprint']['contradictions'][0]['resolution_status'])
        self.assertIsNone(run['resource_ledger']['outputs']['minimum_electricity_kJ'])
        self.assertIsNone(run['resource_ledger']['outputs']['upstream_energy_kJ'])
        self.assertEqual('UNKNOWN', run['blueprint']['decomposition_graph'][-1]['properties']['applicability'])

    def test_request_rejects_unsupported_scope_without_fallback(self):
        for key, value in [('physical_execution', True), ('physical_execution', 0),
                ('feedstocks', []), ('formula', 'D2O'), ('amount_mol', '2'),
                ('temperature_k', '350'), ('phase', 'gas'), ('intent', 'fabricate'),
                ('amount_mol', 1), ('isotope_status', 'RESOLVED')]:
            bad = deepcopy(self.doc); bad[key] = value
            with self.subTest(key=key,value=value), self.assertRaises(ValueError):
                parse_request(encode(bad))

    def test_request_requires_closed_fields_and_valid_id(self):
        for field in self.doc:
            bad=deepcopy(self.doc); del bad[field]
            with self.subTest(field=field), self.assertRaises(ValueError): parse_request(encode(bad))
        for rid in ['', 'a', 'REQ:'+'a'*97, 'REQ:ends-', None]:
            bad=deepcopy(self.doc);bad['request_id']=rid
            with self.subTest(rid=rid), self.assertRaises(ValueError): parse_request(encode(bad))
        bad=deepcopy(self.doc);bad['extra']=True
        with self.assertRaises(ValueError): parse_request(encode(bad))

    def test_duplicate_nonfinite_float_and_oversize_json_reject(self):
        for raw in [b'{"request_id":"a","request_id":"b"}', b'{"x":NaN}',
                    b'{"x":1.0}', b' ' * 16385, b'{']:
            with self.subTest(raw=raw[:20]), self.assertRaises(ValueError): parse_request(raw)

    def test_revision_and_reference_bytes_are_required(self):
        for rev in ['unknown', '', '0'*40, None]:
            with self.subTest(rev=rev), self.assertRaises(ValueError): build(self.raw,code_revision=rev)
        with self.assertRaises(ValueError): build(self.raw,code_revision=REV,reference_raw=REFERENCE.read_bytes()+b' ')

    def test_generic_unsupported_plan_stays_conservative(self):
        bp=BrahmaEngine(REV).plan(BrahmaResearchRequest('research','unknown target'))
        self.assertEqual([],bp.pathways)

    def test_numerical_bug_is_rejected_by_second_algorithm(self):
        original=evaluate(load_manifest())
        original['outputs']['heat_into_surroundings_kJ']='-285.830'
        with patch('src.brahma.phase1_benchmark.water_reference.evaluate',return_value=original):
            with self.assertRaisesRegex(ValueError,'ACCOUNTING_REJECTED'):
                build(self.raw,code_revision=REV)

    @staticmethod
    def _reseal(run):
        candidate = deepcopy(run)
        body = deepcopy(candidate['blueprint'])
        body.pop('provenance_fingerprint', None)
        envelope = deepcopy(candidate)
        envelope.pop('run_sha256', None)
        envelope.pop('blueprint', None)
        candidate['blueprint']['provenance_fingerprint'] = sha256(
            encode({'run': envelope, 'blueprint': body})
        ).hexdigest()
        envelope = deepcopy(candidate)
        envelope.pop('run_sha256', None)
        candidate['run_sha256'] = sha256(encode(envelope)).hexdigest()
        return candidate

    def test_mahesh_interface_is_executed_and_overgrant_rejects(self):
        with patch('src.brahma.phase1_benchmark.MaheshEngine.evaluate',
                   side_effect=RuntimeError('MAHESH_NOT_REACHED')):
            with self.assertRaisesRegex(RuntimeError, 'MAHESH_NOT_REACHED'):
                build(self.raw, code_revision=REV)
        overgrant = SafetyDecision(GovernanceDecision.ALLOW_BENIGN_EXECUTION,
                                   'caller requested execution')
        with patch('src.brahma.phase1_benchmark.MaheshEngine.evaluate',
                   return_value=overgrant):
            with self.assertRaisesRegex(ValueError, 'MAHESH_SIMULATION_ONLY'):
                build(self.raw, code_revision=REV)

    def test_resealed_semantic_attacks_reject(self):
        baseline = build(self.raw, code_revision=REV)

        def duplicate_claim(run):
            run['claim_ledger'][1]['claim_id'] = run['claim_ledger'][0]['claim_id']

        def dangling_source(run):
            run['claim_ledger'][0]['source_ids'] = ['SRC:WAT:MISSING:v1']

        def duplicate_node(run):
            run['blueprint']['decomposition_graph'][1]['node_id'] = \
                run['blueprint']['decomposition_graph'][0]['node_id']

        def promote_pathway(run):
            run['blueprint']['pathways'][0]['evidence_state'] = 'ENGINEERING-FEASIBLE'

        def remove_gate(run):
            del run['gates']['acceptance_state']

        def nonfinite_quantity(run):
            run['resource_ledger']['outputs']['water_mass_g'] = 'NaN'
            run['reference_accounting']['outputs']['water_mass_g'] = 'NaN'

        def negative_feedstock(run):
            run['reference_accounting']['inputs']['hydrogen_mol'] = '-1'

        def invent_energy(run):
            run['resource_ledger']['outputs']['minimum_electricity_kJ'] = '0'
            run['reference_accounting']['outputs']['minimum_electricity_kJ'] = '0'

        def alter_vishnu_checks(run):
            checks = list(run['verification']['checks'])
            checks[0] = 'CALLER_SUPPLIED_CHECK'
            run['verification']['checks'] = checks

        def alter_vishnu_errors(run):
            run['verification']['errors'] = ('CALLER_SUPPLIED_ERROR',)

        def change_claim_statement(run):
            run['claim_ledger'][0]['statement'] = 'Unsupported material capability claim.'

        def change_claim_label(run):
            run['claim_ledger'][0]['evidence_kind'] = 'EXPERIMENTALLY_VERIFIED'

        def change_source_title(run):
            run['source_ledger'][0]['title'] = 'Caller supplied title'

        def change_source_url(run):
            run['source_ledger'][0]['url'] = 'https://example.invalid/caller'

        def empty_assumption_links(run):
            run['blueprint']['assumptions'][0]['claim_ids'] = []
            run['blueprint']['assumptions'][0]['source_ids'] = []

        def empty_contradiction_links(run):
            run['blueprint']['contradictions'][0]['claim_ids'] = []
            run['blueprint']['contradictions'][0]['source_ids'] = []

        def add_orphan_claim(run):
            record = deepcopy(run['claim_ledger'][0])
            record['claim_id'] = 'CLM:WAT:ORPHAN:v1'
            run['claim_ledger'].append(record)

        def add_orphan_source(run):
            record = deepcopy(run['source_ledger'][0])
            record['source_id'] = 'SRC:WAT:ORPHAN:v1'
            run['source_ledger'].append(record)

        def add_orphan_assumption(run):
            record = deepcopy(run['blueprint']['assumptions'][0])
            record['assumption_id'] = 'ASM:WAT:ORPHAN:v1'
            run['blueprint']['assumptions'].append(record)

        def add_orphan_contradiction(run):
            record = deepcopy(run['blueprint']['contradictions'][0])
            record['contradiction_id'] = 'CTR:WAT:ORPHAN:v1'
            run['blueprint']['contradictions'].append(record)

        def alter_nested_assumption(run):
            run['blueprint']['pathways'][0]['assumptions'][0]['statement'] = 'Caller override'

        def alter_pathway_inputs(run):
            run['blueprint']['pathways'][0]['required_inputs'] = ['2 mol H2', '1 mol O2']

        def promote_node_evidence_kind(run):
            run['blueprint']['decomposition_graph'][0]['properties']['evidence_kind'] = \
                'EXPERIMENTALLY_VERIFIED'

        def claim_arbitrary_matter_pathway(run):
            run['blueprint']['pathways'][0]['description'] = \
                'Arbitrary matter creation was experimentally demonstrated.'

        def clear_pathway_uncertainties(run):
            run['blueprint']['pathways'][0]['uncertainties'] = []

        def change_request_target(run):
            run['blueprint']['request']['target_name'] = 'arbitrary matter'

        def add_root_capability_claim(run):
            run['capability_claim'] = 'arbitrary matter creation'

        def add_blueprint_capability_claim(run):
            run['blueprint']['capability_claim'] = 'arbitrary matter creation'

        def promote_quantity_evidence(run):
            run['resource_ledger']['quantity_evidence'] = 'EXPERIMENTALLY_VERIFIED'

        def claim_free_energy_measured(run):
            run['resource_ledger']['energy_kind'] = 'FREE_ENERGY_MEASURED'

        def clear_resource_source_uncertainty(run):
            run['resource_ledger']['source_uncertainty'] = {}

        def replace_resource_ledger_id(run):
            run['resource_ledger']['ledger_id'] = 'LEDGER:WAT:REPLACED:v1'

        def add_resource_release_authorized(run):
            run['resource_ledger']['release_authorized'] = True

        def add_mahesh_release_authorized(run):
            run['mahesh_verification']['release_authorized'] = True

        def add_mahesh_physical_capability_claim(run):
            run['mahesh_verification']['capability_claim'] = 'physical execution safe'

        def replace_schema_version(run):
            run['schema_version'] = 'om-phase1-arbitrary/v9'

        def replace_scope(run):
            run['scope'] = 'ARBITRARY_MATTER_PHYSICAL_EXECUTION'

        def replace_declared_revision(run):
            run['declared_code_revision'] = 'c' * 40

        def add_unknown_node_property(run):
            run['blueprint']['decomposition_graph'][0]['properties']['release_authorized'] = True

        def add_unknown_accounting_key(run):
            run['reference_accounting']['capability_claim'] = 'physical production'

        def remove_resource_ledger_id(run):
            del run['resource_ledger']['ledger_id']

        def remove_mahesh_reason(run):
            del run['mahesh_verification']['reason']

        def remove_unknown(run, value):
            run['blueprint']['missing_knowledge'].remove(value)
            run['blueprint']['pathways'][0]['blockers'].remove(value)

        attacks = (
            duplicate_claim, dangling_source, duplicate_node, promote_pathway,
            remove_gate, nonfinite_quantity, negative_feedstock, invent_energy,
            alter_vishnu_checks, alter_vishnu_errors,
            change_claim_statement, change_claim_label, change_source_title,
            change_source_url, empty_assumption_links, empty_contradiction_links,
            add_orphan_claim, add_orphan_source, add_orphan_assumption,
            add_orphan_contradiction, alter_nested_assumption, alter_pathway_inputs,
            promote_node_evidence_kind, claim_arbitrary_matter_pathway,
            clear_pathway_uncertainties, change_request_target,
            add_root_capability_claim, add_blueprint_capability_claim,
            promote_quantity_evidence, claim_free_energy_measured,
            clear_resource_source_uncertainty, replace_resource_ledger_id,
            add_resource_release_authorized, add_mahesh_release_authorized,
            add_mahesh_physical_capability_claim, replace_schema_version,
            replace_scope, replace_declared_revision, add_unknown_node_property,
            add_unknown_accounting_key, remove_resource_ledger_id,
            remove_mahesh_reason,
            lambda r: remove_unknown(r, 'isotopic_composition_and_sample_provenance'),
            lambda r: remove_unknown(r, 'validated_quantum_kinetic_or_dynamic_solver'),
            lambda r: remove_unknown(r, 'immutable_retrieved_source_bytes'),
        )
        for attack in attacks:
            candidate = deepcopy(baseline)
            attack(candidate)
            with self.subTest(attack=attack), self.assertRaises(ValueError):
                validate_candidate_run(self._reseal(candidate))

    def test_artifact_and_provenance_mismatch_reject(self):
        run = build(self.raw, code_revision=REV)
        run['run_sha256'] = 'f' * 64
        with self.assertRaisesRegex(ValueError, 'RUN_PROVENANCE_MISMATCH'):
            validate_candidate_run(run)
        run = build(self.raw, code_revision=REV)
        run['reference_raw_sha256'] = 'f' * 64
        with self.assertRaisesRegex(ValueError, 'REFERENCE_PROVENANCE_MISMATCH'):
            validate_candidate_run(self._reseal(run))


class WaterAccountingVerificationTests(unittest.TestCase):
    def setUp(self):
        self.manifest=REFERENCE.read_bytes();self.good=evaluate(load_manifest())

    def test_valid_accounting_is_not_release_approval(self):
        v=VishnuEngine().verify_water_accounting(self.manifest,encode(self.good))
        self.assertTrue(v.passed); self.assertEqual(8,len(v.checks))
        self.assertFalse(v.release_authorized);self.assertFalse(v.physical_execution)
        self.assertFalse(VishnuEngine().verify({},{}).passed)

    def test_every_computed_number_has_a_negative_control(self):
        for field in self.good['outputs']:
            if self.good['outputs'][field] is None: continue
            bad=deepcopy(self.good);bad['outputs'][field]='123.456'
            with self.subTest(field=field):
                self.assertFalse(verify_reference_accounting(self.manifest,encode(bad)).passed)

    def test_missing_checks_and_success_flags_cannot_mask_bad_arithmetic(self):
        bad=deepcopy(self.good);bad['outputs']['mass_residual_g']='0'
        bad['checks']={k:True for k in bad['checks']}
        self.assertFalse(verify_reference_accounting(self.manifest,encode(bad)).passed)
        bad=deepcopy(self.good);bad['checks']['hydrogen_atom_balance']=1
        self.assertFalse(verify_reference_accounting(self.manifest,encode(bad)).passed)

    def test_unknown_energy_coverage_units_and_scope_cannot_change(self):
        mutations=[lambda m:m['outputs'].update(minimum_electricity_kJ='0'),
                   lambda m:m['outputs'].update(upstream_energy_kJ='0'),
                   lambda m:m['source_uncertainty'].update(coverage='95 percent'),
                   lambda m:m['outputs'].update(heat_into_system_kJ='-285830'),
                   lambda m:m['boundary'].update(physical_device_present=True),
                   lambda m:m.update(limitations=[])]
        for mutate in mutations:
            bad=deepcopy(self.good);mutate(bad)
            self.assertFalse(verify_reference_accounting(self.manifest,encode(bad)).passed)

    def test_changed_reference_or_metadata_is_not_accepted(self):
        m=json.loads(self.manifest);m['reaction']['species'][1]['coefficient']['denominator']='3'
        self.assertFalse(verify_reference_accounting(encode(m),encode(self.good)).passed)
        bad=deepcopy(self.good);bad['sources'][0]['url']='https://example.invalid/reference'
        self.assertFalse(verify_reference_accounting(self.manifest,encode(bad)).passed)

    def test_context_precision_does_not_change_results(self):
        old=getcontext().prec
        try:
            getcontext().prec=3
            self.assertTrue(verify_reference_accounting(self.manifest,encode(self.good)).passed)
        finally: getcontext().prec=old

    def test_malformed_records_fail_closed(self):
        for raw in [b'{}',b'[]',b'{"x":NaN}',b'{"x":1.0}',b'{"x":1,"x":2}',b' '*65537]:
            self.assertFalse(verify_reference_accounting(self.manifest,raw).passed)


if __name__=='__main__': unittest.main()
