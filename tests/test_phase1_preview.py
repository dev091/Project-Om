"""Business-contract and analytical-preview regression tests (offline only)."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
from src.brahma import phase1 as p
from src.vishnu.water_reference import verify_reference

class PreviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = [(p.ROOT/path).read_bytes() for path in p.FILES]
        cls.report = p.build_preview(*cls.raw)
    def test_closed_request_reaches_blueprint(self):
        self.assertEqual(len(self.report["blueprint"]["decomposition_graph"]), 8)
        self.assertEqual(len(self.report["blueprint"]["pathways"]), 1)
    def test_stable_ids_and_parent_chain(self):
        nodes = self.report["blueprint"]["decomposition_graph"]
        self.assertIsNone(nodes[0]["parent_id"])
        self.assertEqual(len({n["node_id"] for n in nodes}), 8)
        for parent, child in zip(nodes, nodes[1:]): self.assertEqual(child["parent_id"], parent["node_id"])
    def test_existing_source_mapping_runs(self):
        self.assertEqual(self.report["source_mapping"]["accepted_mappings"], 4)
        self.assertEqual(self.report["source_mapping"]["source_bodies_authenticated"], 0)
    def test_claim_links_and_stable_assumptions(self):
        b = self.report["blueprint"]; ids = {s["source_id"] for s in b["sources"]}
        for c in b["claims"]: self.assertTrue(set(c["source_ids"]) <= ids)
        self.assertEqual(len({a["assumption_id"] for a in b["assumptions"]}), len(b["assumptions"]))
    def test_unknowns_preserved(self):
        self.assertTrue(self.report["blueprint"]["unknowns"])
        for name in ("minimum_electricity_kJ", "upstream_energy_kJ"):
            q=next(x for x in self.report["blueprint"]["resources"] if x["name"]==name)
            self.assertIsNone(q["value"]); self.assertEqual(q["status"], "UNKNOWN")
    def test_no_claim_of_acceptance(self):
        r = self.report["readiness"]
        self.assertFalse(r["phase1_complete"]); self.assertFalse(r["physical_execution"])
        self.assertEqual(r["status"], "BLOCKED_SCIENTIFIC_ACCEPTANCE")
        self.assertEqual(len(r["source_gaps"]), 4)
    def test_rational_verification_passes(self):
        self.assertEqual(self.report["numerical_verification"]["result"], "PASS_NUMERICAL_CONSISTENCY")
        self.assertTrue(all(self.report["numerical_verification"]["checks"].values()))
    def test_deterministic_repeated_build(self):
        self.assertEqual(p.canonical(self.report), p.canonical(p.build_preview(*self.raw)))
    def test_inputs_are_not_modified(self):
        before = copy.deepcopy(self.raw); p.build_preview(*self.raw); self.assertEqual(before, self.raw)
    def test_unsupported_request_fields(self):
        for field, value in (("target","CO2"),("phase","gas"),("amount_mol","2"),
            ("temperature_K","300"),("pressure_bar","2"),("physical_execution",True),
            ("physical_execution",0),("hydrogen_mol",1),("request_id","anything")):
            with self.subTest(field=field,value=value):
                obj=json.loads(self.raw[0]); obj[field]=value
                with self.assertRaises(ValueError): p.build_preview(p.canonical(obj),*self.raw[1:])
    def test_missing_and_extra_request_fields(self):
        obj=json.loads(self.raw[0]); obj["extra"]="x"
        with self.assertRaises(ValueError): p.build_preview(p.canonical(obj),*self.raw[1:])
        del obj["extra"]; del obj["target"]
        with self.assertRaises(ValueError): p.build_preview(p.canonical(obj),*self.raw[1:])
    def test_duplicate_request_keys(self):
        raw=self.raw[0].replace(b'"target":',b'"target":"H2O","target":')
        with self.assertRaises(ValueError): p.build_preview(raw,*self.raw[1:])
    def test_source_bytes_must_match(self):
        bad=list(self.raw); bad[1]+=b" "
        with self.assertRaises(ValueError): p.build_preview(*bad)
    def test_numerical_error_detected(self):
        manifest=json.loads(self.raw[1]); observed=copy.deepcopy(self.report["reference_result"])
        for key in observed["outputs"]:
            with self.subTest(key=key):
                broken=copy.deepcopy(observed); broken["outputs"][key]="999"
                self.assertEqual(verify_reference(manifest,broken)["result"],"REJECT")
    def test_unknown_energy_cannot_be_zero(self):
        bad=copy.deepcopy(self.report["reference_result"]); bad["outputs"]["minimum_electricity_kJ"]="0"
        self.assertEqual(verify_reference(json.loads(self.raw[1]),bad)["result"],"REJECT")
    def test_metadata_drift_detected(self):
        bad=copy.deepcopy(self.report["reference_result"]); bad["reference_state"]["pressure_bar"]="2"
        self.assertEqual(verify_reference(json.loads(self.raw[1]),bad)["result"],"REJECT")
    def test_malformed_result_rejects(self):
        for bad in ({}, None, {"outputs":{}}, {"outputs":{"water_mol":"NaN"}}):
            self.assertEqual(verify_reference(json.loads(self.raw[1]),bad)["result"],"REJECT")
    def test_extra_output_field_rejects(self):
        bad=copy.deepcopy(self.report["reference_result"]); bad["outputs"]["yield"]="1"
        self.assertEqual(verify_reference(json.loads(self.raw[1]),bad)["result"],"REJECT")
    def test_software_is_not_a_scientific_reviewer(self):
        v=self.report["numerical_verification"]
        for k in ("scientific_acceptance","publisher_authentication","physical_execution","independent_reviewer"):
            self.assertIs(v[k],False)
    def test_generic_kernel_not_silently_replaced(self):
        from src.brahma.core import BrahmaEngine
        from src.brahma.schemas import BrahmaResearchRequest
        self.assertEqual(BrahmaEngine().plan(BrahmaResearchRequest("Research", "water")).pathways, [])
    def test_nonobject_output_rejects_without_crashing(self):
        for outputs in ([], ["water_mol"], "water_mol", 1, True):
            broken=copy.deepcopy(self.report["reference_result"]); broken["outputs"]=outputs
            self.assertEqual(verify_reference(json.loads(self.raw[1]),broken)["result"],"REJECT")
    def test_nonobject_inputs_reject_without_crashing(self):
        for value in ([], "reference", 1, True, None):
            self.assertEqual(verify_reference(value,self.report["reference_result"])["result"],"REJECT")
            self.assertEqual(verify_reference(json.loads(self.raw[1]),value)["result"],"REJECT")
