"""Closed digital route: fields, repeatability, negative controls and no promotion."""
from copy import deepcopy
from decimal import getcontext
from hashlib import sha256
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from src.brahma.core import BrahmaEngine
from src.brahma.schemas import BrahmaResearchRequest
from src.brahma.phase1_benchmark import build, encode, parse_request, REQUEST, REFERENCE
from src.vishnu.core import VishnuEngine
from src.vishnu.water_accounting import verify_reference_accounting
from src.simulation.water_reference import evaluate, load_manifest

REV = 'b260c839bbe0c62ef8848c330a44b57a6d221557'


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

    def test_new_request_or_revision_changes_provenance(self):
        a = build(self.raw, code_revision=REV)
        self.doc['request_id'] = 'REQ:WAT:DIFFERENT:v1'
        b = build(encode(self.doc), code_revision=REV)
        c = build(self.raw, code_revision='c' * 40)
        self.assertNotEqual(a['run_sha256'], b['run_sha256'])
        self.assertNotEqual(a['run_sha256'], c['run_sha256'])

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
