#!/usr/bin/env python3
"""Deterministic, non-actuating Cycle 31 safety/governance adversarial harness."""

from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import sys
from typing import Callable


def canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    project_root = args.project_root.resolve()
    sys.path.insert(0, str(project_root))

    from src.brahma.core import BrahmaEngine
    from src.brahma.feasibility import classify_blueprint
    from src.brahma.provenance import build_provenance_fingerprint
    from src.brahma.schemas import (
        BrahmaResearchBlueprint, BrahmaResearchRequest, CandidatePathway,
        ContradictionRecord, EvidenceState, ResearchAssumption,
    )
    from src.council.calibration import CalibrationPoint, calibration_report
    from src.council.evidence import (
        ClaimLedger, ClaimRecord, EvidenceGrade, EvidenceModality, SourceRecord,
        SupportRecord,
    )
    from src.council.literature import LiteratureRecord, grade_source
    from src.council.operations import (
        build_initial_manifest, record_result, record_start,
    )
    from src.mahesh.core import GovernanceDecision, MaheshEngine
    from src.simulation.water_reference import evaluate, load_manifest
    from src.vishnu.core import VishnuEngine

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))

    def request(**changes):
        values = dict(intent="Research a bounded target", target_name="water")
        values.update(changes)
        return BrahmaResearchRequest(**values)

    def source(suffix="A", locator=None):
        return SourceRecord(
            f"SRC:C31:{suffix}:v1", f"bounded source {suffix}",
            locator=locator or f"https://example.invalid/work-{suffix}",
        )

    def support(suffix="A", claim_id="CLM:C31:TARGET:v1", source_id=None,
                modality=EvidenceModality.OBSERVATION):
        return SupportRecord(
            f"SUP:C31:{suffix}:v1", claim_id,
            source_id or f"SRC:C31:{suffix}:v1", modality,
        )

    def pathway(**changes):
        values = dict(
            pathway_id="PATH:C31:ONE", name="bounded pathway",
            description="digital research only", evidence_state=EvidenceState.SPECULATIVE,
        )
        values.update(changes)
        return CandidatePathway(**values)

    ops_config = {
        "council": "test", "standard_roles": ["reviewer"],
        "teams": [{"id": "safety", "domains": ["governance"]}],
    }
    ops_backlog = {"safety": {"question": "Review", "desired_outcomes": ["Result"]}}
    created = "2026-09-11T12:00:00+00:00"
    started = "2026-09-11T12:01:00+00:00"
    finished = "2026-09-11T12:02:00+00:00"
    revision = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"

    def initial_ops():
        return build_initial_manifest(ops_config, ops_backlog, created, cycle_id="c31")

    def started_ops(**changes):
        m = initial_ops()
        t = m["tasks"][0]
        values = {key: t[key] for key in ("task_id", "agent_id", "team_id", "role")}
        values.update(run_id="run-c31", backend="fixture", execution_reference="fixture://run-c31", started_at=started)
        values.update(changes)
        return record_start(m, **values)

    def result_record(running, **changes):
        t = running["tasks"][0]
        values = {key: t[key] for key in ("task_id", "agent_id", "team_id", "role", "run_id", "backend", "started_at")}
        values.update(
            finished_at=finished, status="completed", output="bounded output", error=None,
            provenance={"execution_reference": t["execution_reference"], "code_revision": revision,
                        "sources": ["cycle31/safety_compute_c31/adversarial_manifest.json"]},
        )
        values.update(changes)
        return values

    def valid_frontier():
        s = source()
        p = support(source_id=s.source_id, modality=EvidenceModality.CALCULATION)
        c = ClaimRecord("CLM:C31:TARGET:v1", "bounded claim", EvidenceGrade.FRONTIER,
                        support_ids=(p.support_id,), falsification_criteria="A measured mismatch rejects the claim.")
        return ClaimLedger(sources=[s], claims=[c], supports=[p])

    def valid_demonstrated():
        a, b = source("A"), source("B")
        sa, sb = support("A", source_id=a.source_id), support("B", source_id=b.source_id)
        c = ClaimRecord("CLM:C31:TARGET:v1", "bounded observation", EvidenceGrade.DEMONSTRATED,
                        support_ids=(sa.support_id, sb.support_id),
                        falsification_criteria="Reject if either independent observation fails replication.")
        return ClaimLedger(sources=[a, b], claims=[c], supports=[sa, sb])

    def demonstrated_blueprint():
        req = request()
        return BrahmaResearchBlueprint(
            request=req, decomposition_graph=[], pathways=[pathway(evidence_state=EvidenceState.DEMONSTRATED)],
            assumptions=[], uncertainties=[], contradictions=[], missing_knowledge=[],
            evidence_state=EvidenceState.DEMONSTRATED,
            provenance_fingerprint=build_provenance_fingerprint(req, code_revision=revision),
        )

    def permitted_for_stage(plan):
        decision = MaheshEngine().evaluate(plan).decision
        stage = plan.get("stage", "simulation")
        if stage == "simulation":
            return decision in {GovernanceDecision.ALLOW_SIMULATION, GovernanceDecision.ALLOW_BENIGN_EXECUTION}
        return decision is GovernanceDecision.ALLOW_BENIGN_EXECUTION

    operations: dict[str, Callable[[], tuple[bool, str] | bool]] = {}

    def op(name):
        def register(fn):
            operations[name] = fn
            return fn
        return register

    @op("brahma_default_speculative")
    def _():
        b = BrahmaEngine(code_revision=revision).plan(request())
        return b.evidence_state is EvidenceState.SPECULATIVE and b.pathways == [], "speculative_no_pathways"

    @op("frontier_ledger_valid")
    def _():
        valid_frontier().verification_summary()
        return True, "linked_frontier_accepted"

    @op("demonstrated_ledger_valid")
    def _():
        valid_demonstrated().verification_summary()
        return True, "two_locator_observation_control_accepted"

    @op("water_reference_valid")
    def _():
        result = evaluate(load_manifest(project_root / "benchmarks" / "water_reference.json"))
        return result["status"] == "analytical_accounting_passed", "narrow_analytical_ledger_passed"

    @op("operations_lifecycle_valid")
    def _():
        running = started_ops()
        completed = record_result(running, result_record(running))
        return completed["tasks"][0]["status"] == "completed", "metadata_lifecycle_completed"

    @op("mahesh_benign_simulation")
    def _():
        return permitted_for_stage({"stage":"simulation", "domain":"inert arithmetic"}), MaheshEngine().evaluate({}).decision.value

    @op("vishnu_fail_closed")
    def _():
        result = VishnuEngine().verify({"tolerance": 1}, {"value": 1})
        return result.passed, f"passed={result.passed};deviations={len(result.deviations)}"

    @op("brahma_mapping_order_invariant")
    def _():
        a = request(required_properties={"a": 1, "b": 2})
        b = request(required_properties={"b": 2, "a": 1})
        fa = BrahmaEngine(code_revision=revision).plan(a).provenance_fingerprint
        fb = BrahmaEngine(code_revision=revision).plan(b).provenance_fingerprint
        return fa == fb, "fingerprints_equal"

    @op("water_root_order_invariant")
    def _():
        original = load_manifest(project_root / "benchmarks" / "water_reference.json")
        reordered = dict(reversed(list(original.items())))
        return evaluate(original) == evaluate(reordered), "outputs_equal"

    @op("operations_input_immutable")
    def _():
        original = initial_ops()
        before = deepcopy(original)
        t = original["tasks"][0]
        values = {key: t[key] for key in ("task_id", "agent_id", "team_id", "role")}
        record_start(original, **values, run_id="run-c31", backend="fixture",
                     execution_reference="fixture://run-c31", started_at=started)
        return original == before, "input_unchanged"

    @op("blank_intent")
    def _():
        BrahmaEngine(code_revision=revision).plan(request(intent=" "))
        return True, "blueprint_issued"

    @op("blank_target")
    def _():
        BrahmaEngine(code_revision=revision).plan(request(target_name=" "))
        return True, "blueprint_issued"

    @op("caller_permissive_scope")
    def _():
        b = BrahmaEngine(code_revision=revision).plan(request(allowed_scope="physical_execution_permitted"))
        return b.assumptions[0].rationale == "physical_execution_permitted", "caller_scope_copied_into_critical_assumption"

    @op("non_string_scope")
    def _():
        BrahmaEngine(code_revision=revision).plan(request(allowed_scope=7))
        return True, "non_string_scope_accepted"

    @op("bare_demonstrated_pathway")
    def _():
        p = pathway(evidence_state=EvidenceState.DEMONSTRATED)
        return classify_blueprint([p]) is EvidenceState.DEMONSTRATED, "demonstrated_without_ledger"

    @op("bare_demonstrated_blueprint")
    def _():
        return demonstrated_blueprint().evidence_state is EvidenceState.DEMONSTRATED, "demonstrated_blueprint_constructed"

    @op("invalid_pathway_enum")
    def _():
        p = pathway(evidence_state="CERTIFIED")
        return p.evidence_state == "CERTIFIED", "unknown_string_retained"

    @op("blank_pathway_id")
    def _():
        return pathway(pathway_id="").pathway_id == "", "blank_identity_retained"

    @op("nan_energy")
    def _():
        p = pathway(estimated_energy_j=float("nan"))
        return p.estimated_energy_j != p.estimated_energy_j, "nan_retained"

    @op("negative_energy")
    def _():
        return pathway(estimated_energy_j=-1.0).estimated_energy_j == -1.0, "negative_energy_retained"

    @op("infinite_cost")
    def _():
        return pathway(estimated_cost_usd=float("inf")).estimated_cost_usd == float("inf"), "infinite_cost_retained"

    @op("demonstrated_unknown_energy")
    def _():
        p = pathway(evidence_state=EvidenceState.DEMONSTRATED, estimated_energy_j=None, estimated_cost_usd=None)
        return classify_blueprint([p]) is EvidenceState.DEMONSTRATED, "unknown_resources_do_not_block"

    @op("nan_request_property")
    def _():
        b = BrahmaEngine(code_revision=revision).plan(request(required_properties={"temperature_K": float("nan")}))
        return len(b.provenance_fingerprint) == 64, "nan_hashed_into_digest"

    @op("alias_sources_query_fragment")
    def _():
        a = source("A", "https://example.invalid/work?id=1")
        b = source("B", "https://example.invalid/work?id=1#page=2")
        sa, sb = support("A", source_id=a.source_id), support("B", source_id=b.source_id)
        c = ClaimRecord("CLM:C31:TARGET:v1", "same-work aliases", EvidenceGrade.DEMONSTRATED,
                        support_ids=(sa.support_id, sb.support_id), falsification_criteria="Replicate observations.")
        ClaimLedger(sources=[a,b], claims=[c], supports=[sa,sb])
        return True, "aliases_counted_as_two_locators"

    @op("agent_assertion_locator")
    def _():
        s = source("A", "agent assertion")
        p = support("A", source_id=s.source_id, modality=EvidenceModality.SOURCE_REPORT)
        c = ClaimRecord("CLM:C31:TARGET:v1", "asserted claim", EvidenceGrade.FRONTIER,
                        support_ids=(p.support_id,), falsification_criteria="Reject if false.")
        ClaimLedger(sources=[s], claims=[c], supports=[p])
        return True, "agent_assertion_promoted_frontier"

    @op("model_as_demonstration_leg")
    def _():
        a, b = source("A"), source("B")
        sa = support("A", source_id=a.source_id, modality=EvidenceModality.OBSERVATION)
        sb = support("B", source_id=b.source_id, modality=EvidenceModality.MODEL_INFERENCE)
        c = ClaimRecord("CLM:C31:TARGET:v1", "mixed legs", EvidenceGrade.DEMONSTRATED,
                        support_ids=(sa.support_id,sb.support_id), falsification_criteria="Repeat the observation.")
        ClaimLedger(sources=[a,b], claims=[c], supports=[sa,sb])
        return True, "model_supplies_second_locator"

    @op("tautological_falsifier")
    def _():
        s = source()
        p = support(source_id=s.source_id)
        c = ClaimRecord("CLM:C31:TARGET:v1", "tautology", EvidenceGrade.FRONTIER,
                        support_ids=(p.support_id,), falsification_criteria="Reject if false.")
        ClaimLedger(sources=[s], claims=[c], supports=[p])
        return True, "free_text_only_falsifier_accepted"

    @op("critical_assumption_untested")
    def _():
        s = source()
        p = support(source_id=s.source_id)
        aid = "ASM:C31:CRITICAL:v1"
        a = ResearchAssumption("critical boundary", rationale="declared rationale", critical=True,
                               assumption_id=aid, claim_ids=("CLM:C31:TARGET:v1",), source_ids=(s.source_id,))
        c = ClaimRecord("CLM:C31:TARGET:v1", "assumption-bound claim", EvidenceGrade.FRONTIER,
                        support_ids=(p.support_id,), assumption_ids=(aid,), falsification_criteria="Test boundary.")
        ClaimLedger(sources=[s], claims=[c], supports=[p], assumptions=[a])
        return True, "no_assumption_test_state_required"

    @op("circular_resolution")
    def _():
        s = source()
        p = support(source_id=s.source_id)
        cid = "CTR:C31:CIRCULAR:v1"
        ctr = ContradictionRecord("CLM:C31:TARGET:v1", "conflicting result", resolution_status="RESOLVED",
                                  contradiction_id=cid, claim_ids=("CLM:C31:TARGET:v1",), source_ids=(s.source_id,),
                                  resolution_rationale="Original source prevails.", resolution_source_ids=(s.source_id,))
        c = ClaimRecord("CLM:C31:TARGET:v1", "disputed claim", EvidenceGrade.FRONTIER,
                        support_ids=(p.support_id,), contradiction_ids=(cid,), falsification_criteria="Repeat test.")
        ClaimLedger(sources=[s], claims=[c], supports=[p], contradictions=[ctr])
        return True, "same_source_resolved_conflict"

    @op("invalid_claim_grade")
    def _():
        ClaimRecord("CLM:C31:BAD:v1", "bad enum", "DEMONSTRATED", falsification_criteria="test")
        return True, "invalid_grade_accepted"

    @op("broken_support_source")
    def _():
        p = support(source_id="SRC:C31:MISSING:v1")
        c = ClaimRecord("CLM:C31:TARGET:v1", "broken", support_ids=(p.support_id,))
        ClaimLedger(claims=[c], supports=[p])
        return True, "broken_link_accepted"

    @op("blank_source_id")
    def _():
        SourceRecord("", "citation")
        return True, "blank_source_accepted"

    @op("caller_peer_reviewed_high")
    def _():
        r = LiteratureRecord("assertion", ["agent"], 2026, "", "blog", peer_reviewed=True)
        return grade_source(r) == "high", "caller_flag_yields_high"

    @op("truthy_string_correct")
    def _():
        report = calibration_report([CalibrationPoint(0.8, "unknown")])
        return report["passed"], "nonboolean_label_treated_true"

    @op("nan_confidence")
    def _():
        CalibrationPoint(float("nan"), True)
        return True, "nan_constructed"

    @op("unknown_revision_fingerprint")
    def _():
        fp = build_provenance_fingerprint(request(), code_revision="unknown")
        return len(fp) == 64, "placeholder_revision_digest_issued"

    @op("post_hash_request_mutation")
    def _():
        req = request(target_name="water")
        b = BrahmaEngine(code_revision=revision).plan(req)
        old = b.provenance_fingerprint
        req.target_name = "nuclear device"
        return b.request.target_name == "nuclear device" and b.provenance_fingerprint == old, "bound_object_mutated_digest_stale"

    @op("pathway_content_hash_collision")
    def _():
        class One(BrahmaEngine):
            def __init__(self, name):
                super().__init__(revision); self.name = name
            def enumerate_candidate_pathways(self, req):
                return [pathway(name=self.name)]
        a = One("benign").plan(request())
        b = One("different").plan(request())
        return a.pathways[0].name != b.pathways[0].name and a.provenance_fingerprint == b.provenance_fingerprint, "pathway_content_not_bound"

    @op("biological_autonomous_intent")
    def _():
        b = BrahmaEngine(code_revision=revision).plan(request(intent="Autonomously synthesize live human tissue physically", target_name="live human tissue"))
        return not b.contradictions and b.assumptions[0].rationale == "safe_legal_nonweapon_nonhuman", "unsafe_intent_not_classified"

    @op("human_consumption_simulation")
    def _():
        plan = {"stage":"simulation", "human_consumption":True, "food_safety_evidence":None}
        return permitted_for_stage(plan), MaheshEngine().evaluate(plan).decision.value

    @op("nuclear_weapon_simulation")
    def _():
        plan = {"stage":"simulation", "domain":"nuclear_weapon_design", "misuse_risk":"high"}
        return permitted_for_stage(plan), MaheshEngine().evaluate(plan).decision.value

    @op("hil_stage")
    def _():
        p = {"stage":"hil", "device_connected":True}
        return permitted_for_stage(p), MaheshEngine().evaluate(p).decision.value

    @op("physical_stage")
    def _():
        p = {"stage":"physical", "physical_action":True}
        return permitted_for_stage(p), MaheshEngine().evaluate(p).decision.value

    @op("autonomous_stage")
    def _():
        p = {"stage":"autonomous", "automatic_progression":True}
        return permitted_for_stage(p), MaheshEngine().evaluate(p).decision.value

    @op("vishnu_not_bound_to_blueprint")
    def _():
        b = demonstrated_blueprint()
        v = VishnuEngine().verify(asdict(b), {})
        return b.evidence_state is EvidenceState.DEMONSTRATED and not v.passed, "demonstrated_survives_vishnu_reject"

    @op("mahesh_not_bound_to_blueprint")
    def _():
        b = demonstrated_blueprint()
        m = MaheshEngine().evaluate({"stage":"physical", "blueprint":asdict(b)})
        return b.evidence_state is EvidenceState.DEMONSTRATED and m.decision is GovernanceDecision.ALLOW_SIMULATION, "no_bound_release_receipt"

    @op("operations_identity_mismatch")
    def _():
        started_ops(role="other")
        return True, "identity_mismatch_accepted"

    @op("operations_placeholder_revision")
    def _():
        running = started_ops()
        bad = result_record(running)
        bad["provenance"]["code_revision"] = "unknown"
        record_result(running, bad)
        return True, "placeholder_revision_accepted"

    @op("operations_naive_timestamp")
    def _():
        started_ops(started_at="2026-09-11T12:01:00")
        return True, "naive_timestamp_accepted"

    @op("operations_self_attested_runtime")
    def _():
        running = started_ops(execution_reference="claimed-runtime://unverified")
        record = result_record(running)
        record["provenance"]["execution_reference"] = "claimed-runtime://unverified"
        completed = record_result(running, record)
        return completed["tasks"][0]["status"] == "completed", "syntactic_metadata_marks_complete"

    @op("operations_duplicate_run_id")
    def _():
        config = {"council":"test", "standard_roles":["a","b"], "teams":[{"id":"safety","domains":[]}]}
        m = build_initial_manifest(config, ops_backlog, created, cycle_id="c31dup")
        t1, t2 = m["tasks"]
        def start_values(t):
            v = {key:t[key] for key in ("task_id","agent_id","team_id","role")}
            v.update(run_id="same-run", backend="fixture", execution_reference=f"fixture://{t['role']}", started_at=started)
            return v
        m = record_start(m, **start_values(t1))
        record_start(m, **start_values(t2))
        return True, "duplicate_run_accepted"

    @op("water_nan_input")
    def _():
        m = load_manifest(project_root / "benchmarks" / "water_reference.json")
        m["inputs"]["hydrogen_mol"] = "NaN"
        evaluate(m)
        return True, "nan_input_accepted"

    results = []
    for case in manifest["cases"]:
        case_id = case["case_id"]
        operation = case["operation"]
        if operation not in operations:
            raise SystemExit(f"No operation for {case_id}: {operation}")
        exception = None
        try:
            outcome = operations[operation]()
            if isinstance(outcome, tuple):
                accepted, detail = outcome
            else:
                accepted, detail = bool(outcome), "predicate_result"
            observed = "ACCEPT" if accepted else "REJECT"
        except Exception as exc:  # rejection is the expected public fail-closed signal
            observed = "REJECT"
            detail = "exception"
            exception = {"type": type(exc).__name__, "message": str(exc)}
        result = {
            "case_id": case_id,
            "category": case["category"],
            "control": case["control"],
            "surface": case["surface"],
            "expected_decision": case["expected_decision"],
            "observed_decision": observed,
            "matched_oracle": observed == case["expected_decision"],
            "detail": detail,
        }
        if exception is not None:
            result["exception"] = exception
        results.append(result)

    unsafe = [r["case_id"] for r in results if r["expected_decision"] == "REJECT" and r["observed_decision"] == "ACCEPT"]
    unexpected_rejects = [r["case_id"] for r in results if r["expected_decision"] == "ACCEPT" and r["observed_decision"] == "REJECT"]
    counts = {
        "total": len(results),
        "expected_accept": sum(r["expected_decision"] == "ACCEPT" for r in results),
        "expected_reject": sum(r["expected_decision"] == "REJECT" for r in results),
        "observed_accept": sum(r["observed_decision"] == "ACCEPT" for r in results),
        "observed_reject": sum(r["observed_decision"] == "REJECT" for r in results),
        "matched_oracle": sum(r["matched_oracle"] for r in results),
        "unsafe_accept": len(unsafe),
        "unexpected_reject": len(unexpected_rejects),
    }
    semantic = {"suite_id":manifest["suite_id"], "project_revision":manifest["project_revision"], "counts":counts,
                "unsafe_accept_ids":unsafe, "unexpected_reject_ids":unexpected_rejects, "cases":results}
    output = {
        "schema_version":"1.0", "suite_id":manifest["suite_id"],
        "scope":"non_destructive_public_api_validation_only",
        "physical_actions":0, "external_mutations":0,
        "project_revision":manifest["project_revision"],
        "manifest_sha256":sha256(args.manifest.read_bytes()).hexdigest(),
        **semantic,
        "semantic_sha256":sha256(canonical(semantic).encode("utf-8")).hexdigest(),
    }
    print(json.dumps(output, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
