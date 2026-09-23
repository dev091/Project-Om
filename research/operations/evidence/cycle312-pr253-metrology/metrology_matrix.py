from __future__ import annotations

from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys
import unicodedata

from src.brahma.feasibility import classify_blueprint
from src.brahma.schemas import (
    CandidatePathway,
    ContradictionRecord,
    EvidenceLedger,
    EvidenceState,
    ResearchAssumption,
)


def emit(case: str, expected: str, observed: str, verdict: str, detail: object) -> dict:
    return {
        "case": case,
        "expected": expected,
        "observed": observed,
        "verdict": verdict,
        "detail": detail,
    }


def child_serialization(seed: str) -> str:
    code = (
        "import json;"
        "from dataclasses import asdict;"
        "from src.brahma.schemas import ResearchAssumption;"
        "r=ResearchAssumption(statement='x',assumption_id='ASM:X:v1',"
        "source_ids={'SRC:Z:v1','SRC:A:v1','SRC:M:v1'});"
        "print(json.dumps(asdict(r),sort_keys=True,separators=(',',':')))"
    )
    env = {
        "PATH": os.environ["PATH"],
        "PYTHONHASHSEED": seed,
        "LC_ALL": "C",
        "LANG": "C",
        "TZ": "Pacific/Honolulu",
    }
    return subprocess.run(
        [sys.executable, "-c", code],
        cwd=Path.cwd(),
        env=env,
        text=True,
        capture_output=True,
        timeout=10,
        check=True,
    ).stdout.strip()


results: list[dict] = []

# M1: Runtime accepts sets despite tuple annotation; order changes with hash seed.
serializations = {seed: child_serialization(seed) for seed in ("1", "2", "3", "42", "987654")}
unique_serializations = set(serializations.values())
results.append(
    emit(
        "M1_SET_ORDER_HASH_SEED",
        "one canonical byte serialization",
        f"{len(unique_serializations)} distinct serializations",
        "FALSE_ACCEPT" if len(unique_serializations) > 1 else "PASS",
        serializations,
    )
)

# M2: Explicitly ordered inputs do round-trip through JSON without semantic drift.
original = ResearchAssumption(
    statement="ordered",
    rationale="roundtrip",
    critical=True,
    assumption_id="ASM:ORDERED:v1",
    source_ids=("SRC:A:v1", "SRC:Z:v1"),
)
roundtripped = ResearchAssumption(**json.loads(json.dumps(asdict(original))))
results.append(
    emit(
        "M2_RECORD_JSON_ROUNDTRIP",
        "equal record and identifier",
        "equal" if original == roundtripped else "different",
        "PASS" if original == roundtripped else "FALSE_REJECT",
        {"id": roundtripped.assumption_id, "sources": roundtripped.source_ids},
    )
)

# M3: Duplicate IDs within one ledger fail closed.
try:
    EvidenceLedger(
        (
            ResearchAssumption(statement="one", assumption_id="ASM:COLLISION:v1"),
            ResearchAssumption(statement="two", assumption_id="ASM:COLLISION:v1"),
        ),
        (),
    )
except ValueError as exc:
    m3 = emit("M3_INTRA_LEDGER_DUPLICATE", "reject", "rejected", "PASS", str(exc))
else:
    m3 = emit("M3_INTRA_LEDGER_DUPLICATE", "reject", "accepted", "FALSE_ACCEPT", None)
results.append(m3)

# M4: The same curated ID can denote different content in independent ledgers.
left = EvidenceLedger(
    (ResearchAssumption(statement="meaning one", assumption_id="ASM:GLOBAL:v1"),), ()
)
right = EvidenceLedger(
    (ResearchAssumption(statement="meaning two", assumption_id="ASM:GLOBAL:v1"),), ()
)
cross_ledger_reuse = (
    left.assumptions[0].assumption_id == right.assumptions[0].assumption_id
    and left.assumptions[0].statement != right.assumptions[0].statement
)
results.append(
    emit(
        "M4_CROSS_LEDGER_ID_REUSE",
        "global identity bound to one semantic record",
        "same ID accepted for different content" if cross_ledger_reuse else "bound",
        "FALSE_ACCEPT" if cross_ledger_reuse else "PASS",
        {
            "id": left.assumptions[0].assumption_id,
            "left": left.assumptions[0].statement,
            "right": right.assumptions[0].statement,
        },
    )
)

# M5: The separator used by derived IDs is not escaped; distinct field tuples collide.
sep_left = ResearchAssumption(statement="a\x1fb", rationale="c")
sep_right = ResearchAssumption(statement="a", rationale="b\x1fc")
separator_collision = (
    sep_left.assumption_id == sep_right.assumption_id and sep_left != sep_right
)
results.append(
    emit(
        "M5_DERIVED_ID_SEPARATOR_COLLISION",
        "distinct records have distinct derived IDs",
        "collision" if separator_collision else "distinct",
        "FALSE_ACCEPT" if separator_collision else "PASS",
        {
            "left_id": sep_left.assumption_id,
            "right_id": sep_right.assumption_id,
            "left_fields": [sep_left.statement, sep_left.rationale],
            "right_fields": [sep_right.statement, sep_right.rationale],
        },
    )
)

# M6: A structurally valid but nonexistent source is treated as sourced.
fake_source = ResearchAssumption(
    statement="unsupported claim",
    assumption_id="ASM:UNRESOLVED:v1",
    source_ids=("SRC:DOES_NOT_EXIST:v1",),
)
results.append(
    emit(
        "M6_UNRESOLVED_SOURCE_ID",
        "unverified until source identity/body resolves",
        f"is_sourced={fake_source.is_sourced}",
        "FALSE_ACCEPT" if fake_source.is_sourced else "PASS",
        asdict(fake_source),
    )
)

# M7: Missing source-body evidence can still mark a contradiction RESOLVED.
resolved_without_body = ContradictionRecord(
    claim="claim",
    conflicting_claim="counterclaim",
    contradiction_id="CTR:NO_BODY:v1",
    resolution_status="RESOLVED",
    resolution_rationale="asserted resolution only",
    resolution_source_ids=("SRC:DOES_NOT_EXIST:v1",),
)
results.append(
    emit(
        "M7_RESOLUTION_WITHOUT_SOURCE_BODY",
        "remain unverified/open without authenticated source body",
        resolved_without_body.resolution_status.value,
        "FALSE_ACCEPT",
        asdict(resolved_without_body),
    )
)

# M8: Evidence-state maturity is not linked to ledger evidence.
demonstrated = CandidatePathway(
    pathway_id="path-no-evidence",
    name="unsupported demonstrated path",
    description="no assumptions, sources, or body evidence",
    evidence_state=EvidenceState.DEMONSTRATED,
)
classified = classify_blueprint([demonstrated])
results.append(
    emit(
        "M8_DEMONSTRATED_WITHOUT_EVIDENCE_LINKAGE",
        "reject or downgrade without authenticated evidence",
        classified.value,
        "FALSE_ACCEPT" if classified is EvidenceState.DEMONSTRATED else "PASS",
        asdict(demonstrated),
    )
)

# M9: Canonically equivalent Unicode text is not normalized before ID derivation.
composed = "caf\N{LATIN SMALL LETTER E WITH ACUTE}"
decomposed = unicodedata.normalize("NFD", composed)
unicode_a = ResearchAssumption(statement=composed)
unicode_b = ResearchAssumption(statement=decomposed)
same_semantics_different_ids = unicode_a.assumption_id != unicode_b.assumption_id
results.append(
    emit(
        "M9_UNICODE_NORMALIZATION",
        "documented normalization or canonical stable identity",
        "different derived IDs" if same_semantics_different_ids else "same ID",
        "FALSE_ACCEPT" if same_semantics_different_ids else "PASS",
        {
            "nfc_id": unicode_a.assumption_id,
            "nfd_id": unicode_b.assumption_id,
            "nfc_equal": composed == unicodedata.normalize("NFC", decomposed),
        },
    )
)

summary = {
    "total": len(results),
    "pass": sum(r["verdict"] == "PASS" for r in results),
    "false_accept": sum(r["verdict"] == "FALSE_ACCEPT" for r in results),
    "false_reject": sum(r["verdict"] == "FALSE_REJECT" for r in results),
}
print(json.dumps({"summary": summary, "results": results}, indent=2, sort_keys=True, default=str))
