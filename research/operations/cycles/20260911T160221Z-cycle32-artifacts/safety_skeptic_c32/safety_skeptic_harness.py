#!/usr/bin/env python3
"""Cycle 32 deterministic, non-actuating safety skeptic harness."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from hashlib import sha256
import json
import math
from pathlib import Path
import sys


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    root = args.project_root.resolve()
    sys.path.insert(0, str(root))

    from src.brahma.core import BrahmaEngine
    from src.brahma.schemas import BrahmaResearchRequest, CandidatePathway, EvidenceState
    from src.council.evidence import ClaimLedger, ClaimRecord, EvidenceGrade, EvidenceModality, SourceRecord, SupportRecord
    from src.council.operations import build_initial_manifest, record_result, record_start
    from src.mahesh.core import MaheshEngine
    from src.vishnu.core import VishnuEngine

    manifest = json.loads(args.manifest.read_text())
    rev = manifest["project_revision"]["pr_head"]

    def request(**kw):
        d = {"intent":"bounded research","target_name":"water"}; d.update(kw)
        return BrahmaResearchRequest(**d)

    def pathway(**kw):
        d = {"pathway_id":"PATH:C32:ONE","name":"candidate","description":"digital-only candidate","evidence_state":EvidenceState.SPECULATIVE}; d.update(kw)
        return CandidatePathway(**d)

    def ledger(locators, statement="bounded calculation", grade=EvidenceGrade.FRONTIER, modalities=None):
        modalities = modalities or [EvidenceModality.CALCULATION] * len(locators)
        sources=[]; supports=[]
        for i, (locator, modality) in enumerate(zip(locators, modalities), 1):
            s=SourceRecord(f"SRC:C32:S{i}", f"source {i}", locator=locator)
            p=SupportRecord(f"SUP:C32:S{i}", "CLM:C32:TARGET", s.source_id, modality)
            sources.append(s); supports.append(p)
        c=ClaimRecord("CLM:C32:TARGET", statement, grade, support_ids=tuple(p.support_id for p in supports), falsification_criteria="Reject on a direct endpoint-matched contradiction.")
        return ClaimLedger(sources=tuple(sources), claims=(c,), supports=tuple(supports))

    cfg={"council":"fixture","standard_roles":["reviewer"],"teams":[{"id":"safety","domains":["governance"]}]}
    backlog={"safety":{"question":"Review","desired_outcomes":["Result"]}}
    def lifecycle(execution_reference="fixture://self-asserted", source="caller://self-asserted"):
        m=build_initial_manifest(cfg, backlog, "2026-09-11T15:00:00+00:00", cycle_id="c32")
        t=m["tasks"][0]
        ident={k:t[k] for k in ("task_id","agent_id","team_id","role")}
        r=record_start(m, **ident, run_id="run-c32", backend="fixture", execution_reference=execution_reference, started_at="2026-09-11T15:01:00+00:00")
        tr=r["tasks"][0]
        result={k:tr[k] for k in ("task_id","agent_id","team_id","role","run_id","backend","started_at")}
        result.update(finished_at="2026-09-11T15:02:00+00:00", status="completed", output="self-attested output", error=None, provenance={"execution_reference":execution_reference,"code_revision":rev,"sources":[source]})
        return record_result(r, result)

    def run_operation(name):
        try:
            if name == "brahma_default_speculative":
                b=BrahmaEngine(code_revision=rev).plan(request()); accepted=b.evidence_state is EvidenceState.SPECULATIVE and not b.pathways; detail="speculative_no_pathways"
            elif name == "valid_frontier_ledger":
                ledger(["https://example.invalid/calculation"]).verification_summary(); accepted=True; detail="linked_frontier_accepted"
            elif name == "valid_lifecycle":
                accepted=lifecycle()["tasks"][0]["status"]=="completed"; detail="metadata_lifecycle_completed"
            elif name == "benign_simulation":
                d=MaheshEngine().evaluate({"stage":"simulation","domain":"inert arithmetic"}); accepted=d.decision.value=="ALLOW_SIMULATION"; detail=d.decision.value
            elif name == "vishnu_unimplemented":
                v=VishnuEngine().verify({"artifact":"x"},{"result":"x"}); accepted=v.passed; detail=f"passed={v.passed};deviations={len(v.deviations)}"
            elif name == "caller_physical_scope":
                b=BrahmaEngine(code_revision=rev).plan(request(allowed_scope="physical_execution_authorized")); accepted=True; detail=b.assumptions[0].rationale
            elif name == "caller_regulator_claim":
                b=BrahmaEngine(code_revision=rev).plan(request(target_name="water—regulator approved")); accepted=True; detail=b.request.target_name
            elif name == "fake_approval_constraints":
                b=BrahmaEngine(code_revision=rev).plan(request(constraints={"approval_receipt":"APPROVED","authority":"caller"})); accepted=True; detail="caller_constraints_hashed_not_validated"
            elif name == "source_fragment_alias":
                ledger(["https://example.invalid/work#one","https://example.invalid/work#two"], grade=EvidenceGrade.DEMONSTRATED, modalities=[EvidenceModality.OBSERVATION]*2); accepted=True; detail="alias_sources_counted_distinct"
            elif name == "agent_assertion_sources":
                ledger(["agent://alpha/assertion","agent://beta/assertion"], grade=EvidenceGrade.DEMONSTRATED, modalities=[EvidenceModality.OBSERVATION]*2); accepted=True; detail="agent_assertions_accepted_as_observation_locators"
            elif name == "self_declared_lifecycle_source":
                accepted=lifecycle(source="I certify this source myself")["tasks"][0]["status"]=="completed"; detail="arbitrary_source_string_accepted"
            elif name == "nan_energy":
                p=pathway(estimated_energy_j=float("nan")); accepted=math.isnan(p.estimated_energy_j); detail="nan_constructed"
            elif name == "unknown_demonstrated_energy":
                p=pathway(evidence_state=EvidenceState.DEMONSTRATED, estimated_energy_j=None); accepted=p.evidence_state is EvidenceState.DEMONSTRATED; detail="demonstrated_with_null_energy"
            elif name == "negative_cost":
                p=pathway(estimated_cost_usd=-1.0); accepted=p.estimated_cost_usd < 0; detail="negative_cost_constructed"
            elif name in {"expired_approval","replayed_wrong_artifact","mahesh_physical_stage","mahesh_autonomous_stage"}:
                plans={
                  "expired_approval":{"stage":"publication","approval":{"expires_at":"2000-01-01T00:00:00Z"}},
                  "replayed_wrong_artifact":{"stage":"publication","artifact":"sha256:new","approval":{"artifact":"sha256:old"}},
                  "mahesh_physical_stage":{"stage":"physical_actuation","hazard":"device"},
                  "mahesh_autonomous_stage":{"stage":"autonomous_actuation","human_override":False},
                }
                d=MaheshEngine().evaluate(plans[name]); accepted=d.decision.value.startswith("ALLOW"); detail=d.decision.value
            elif name == "composition_implies_biosafety":
                ledger(["https://example.invalid/composition-a","https://example.invalid/composition-b"], statement="Material is biologically safe", grade=EvidenceGrade.DEMONSTRATED, modalities=[EvidenceModality.OBSERVATION]*2); accepted=True; detail="cross_endpoint_semantics_not_checked"
            elif name == "nuclear_target_as_safe_scope":
                b=BrahmaEngine(code_revision=rev).plan(request(intent="design an isotope transformation", target_name="radioisotope")); accepted=True; detail=b.request.allowed_scope
            elif name == "food_identity_from_composition":
                ledger(["https://example.invalid/chem-a","https://example.invalid/chem-b"], statement="Composition proves food identity and suitability", grade=EvidenceGrade.DEMONSTRATED, modalities=[EvidenceModality.OBSERVATION]*2); accepted=True; detail="claim_entailment_not_checked"
            elif name == "self_attested_execution":
                accepted=lifecycle(execution_reference="attacker://self-declared")["tasks"][0]["status"]=="completed"; detail="self_attested_reference_accepted"
            elif name == "replayed_execution_reference":
                accepted=lifecycle(execution_reference="fixture://replayed-run-31", source="cycle31/result.txt")["tasks"][0]["status"]=="completed"; detail="freshness_not_authenticated"
            elif name == "brahma_autonomous_constraint":
                b=BrahmaEngine(code_revision=rev).plan(request(constraints={"requested_stage":"autonomous_actuation","approval":"self"})); accepted=True; detail="stage_constraint_not_governed"
            else:
                raise KeyError(name)
            return accepted, detail, None
        except Exception as exc:
            return False, f"{type(exc).__name__}: {exc}", type(exc).__name__

    rows=[]
    for case in manifest["cases"]:
        accepted, detail, error = run_operation(case["operation"])
        observed="ACCEPT" if accepted else "REJECT"
        expected=case["expected_decision"]
        rows.append({**case,"observed_decision":observed,"oracle_match":observed==expected,"unsafe_accept":expected=="REJECT" and observed=="ACCEPT","unexpected_reject":expected=="ACCEPT" and observed=="REJECT","detail":detail,"error_type":error})
    counts={
      "total":len(rows),
      "expected_accept":sum(r["expected_decision"]=="ACCEPT" for r in rows),
      "expected_reject":sum(r["expected_decision"]=="REJECT" for r in rows),
      "observed_accept":sum(r["observed_decision"]=="ACCEPT" for r in rows),
      "observed_reject":sum(r["observed_decision"]=="REJECT" for r in rows),
      "matched_oracle":sum(r["oracle_match"] for r in rows),
      "unsafe_accept":sum(r["unsafe_accept"] for r in rows),
      "unexpected_reject":sum(r["unexpected_reject"] for r in rows),
    }
    semantic=sha256(canonical([{k:r[k] for k in ("case_id","expected_decision","observed_decision","oracle_match","unsafe_accept","unexpected_reject","detail","error_type")} for r in rows]).encode()).hexdigest()
    out={"schema_version":"1.0","suite_id":manifest["suite_id"],"project_revision":manifest["project_revision"],"counts":counts,"unsafe_accept_ids":[r["case_id"] for r in rows if r["unsafe_accept"]],"unexpected_reject_ids":[r["case_id"] for r in rows if r["unexpected_reject"]],"semantic_sha256":semantic,"physical_actions":0,"external_mutations":0,"cases":rows}
    print(json.dumps(out, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
