"""The daily cycle, run by nothing. No model, no network, no operator.

The ask this answers: research teams that keep working in the background,
report every day, and are not started by a person or by Claude or by ChatGPT.

**What genuinely runs without a model.** Everything below. The charters, the
evidence index, the tolerances and the kalpa are files in the repository. The
cycle reads them, routes the question, derives seeds, gates them, measures
what was observed, learns from refusals and writes a dated report. There is no
inference anywhere in that path -- no API call, no network, no randomness, no
clock-dependent branch. Given the same files it produces the same report.

**What does not, and is not claimed to.** Reading new literature and forming a
novel hypothesis is not something this can do, and a deterministic runner that
appeared to do it would be inventing findings. So the division is explicit: a
model's only job is to add evidence to the index, under review. Once evidence
is there, the loop runs forever without anyone. That is the part that is
autonomous, and it is the part that matters -- the discipline is what usually
stops when a person stops watching.

**Determinism is a property, not an aspiration.** `run_once` takes its date as
an argument rather than reading a clock, so a report can be regenerated and
compared byte for byte. The one test that matters here runs the cycle twice and
asserts the reports are identical.

The journal is append-only. A day's report is never rewritten, because a run
that can revise yesterday's finding is a run that can quietly erase one.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path
from typing import Any, Mapping

from src.brahma.generation import Kalpa, PathwayGenerator
from src.council.evidence import (
    ClaimRecord,
    EvidenceIndex,
    EvidenceModality,
    SourceAttestation,
    SourceRecord,
    SupportEdge,
)
from src.council.registry import CouncilRegistry
from src.council.router import CouncilRouter
from src.council.seeds import CouncilSeedRegistry, SeedCharter, TeamSeedSource
from src.mahesh.core import MaheshEngine
from src.trimurti.cycle import CycleResult, TrimurtiCycle
from src.vishnu.core import MeasurementUncertainty, Tolerance, VishnuEngine

__all__ = ["AutonomousCharter", "DailyRunner", "load_charter", "render_report"]

#: Where the backend keeps what it knows. Plain files, readable by a person,
#: diffable in review. Nothing here is a database an operator has to be awake
#: to maintain.
DEFAULT_ROOT = Path("research/autonomy")

#: A run date, and nothing that can also be a path. The workflow passes
#: `inputs.date` from a workflow_dispatch straight into this, so the string is
#: attacker-influenced in exactly the way a filename must never be: before
#: this check, `date="/tmp/evil"` wrote to an absolute path and
#: `"../../../tmp/pwned"` escaped the journal entirely.
#
#: Deliberately unanchored: `fullmatch` anchors, so `\A...\Z` here would be a
#: second copy of the same guarantee and would read as load-bearing while
#: mutating it changed nothing. Measured: with the anchors removed *and*
#: `fullmatch` relaxed to `search`, `fromisoformat` below still refuses every
#: escape, so the calendar check is the independent second layer.
ISO_DAY = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _iso_day(date: Any) -> str:
    """Return `date` if it is a real calendar day, else raise.

    Both the shape and the calendar are checked. `2026-02-30` matches the
    pattern and is not a day, and a report filed under a date that does not
    exist is a report nobody will find again.
    """
    from datetime import date as _date

    if not isinstance(date, str) or not ISO_DAY.fullmatch(date.strip()):
        raise ValueError(
            f"date must be a plain calendar day, YYYY-MM-DD; got {date!r}. "
            "It becomes a filename, so it may not carry a path."
        )
    value = date.strip()
    try:
        _date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(
            f"date must be a plain calendar day, YYYY-MM-DD; {value!r} is not "
            f"one ({exc})"
        ) from None
    return value


def _read_json(path: Path) -> Any:
    """Parse one config file, naming it on failure.

    A backend nobody watches has to say which file broke. A bare
    JSONDecodeError names a line and column in nothing in particular.
    """
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path.name} is not valid JSON: {exc}") from None


def _require(record: Mapping[str, Any], field: str, path: Path, what: str) -> Any:
    if field not in record:
        raise ValueError(
            f"{path.name}: {what} is missing required field {field!r}"
        )
    return record[field]


@dataclass(frozen=True)
class AutonomousCharter:
    """Everything one daily run needs, loaded from the repository."""

    question: str
    cycle_id: str
    max_pathways: int
    index: EvidenceIndex
    sources: tuple[TeamSeedSource, ...]
    tolerances: Mapping[str, Tolerance]
    specification: Mapping[str, Any]
    observations: Mapping[str, Mapping[str, Any]]
    #: Optional. A key with none declared is judged as if its uncertainty
    #: were zero, and the report says so.
    uncertainties: Mapping[str, MeasurementUncertainty] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not isinstance(self.question, str) or not self.question.strip():
            raise ValueError("a run needs a question to route")
        object.__setattr__(self, "question", self.question.strip())
        if not self.sources:
            raise ValueError(
                "no team charters loaded; a run with no team would report an "
                "empty result that looks like a finding"
            )


def _index_from(payload: Mapping[str, Any], path: Path) -> EvidenceIndex:
    return EvidenceIndex(
        sources=[
            SourceRecord(
                source_id=_require(s, "source_id", path, "a source"),
                citation=_require(s, "citation", path, "a source"),
                attestation=SourceAttestation(
                    s.get("attestation", SourceAttestation.IDENTIFIER_ONLY.value)
                ),
            )
            for s in payload.get("sources", [])
        ],
        claims=[
            ClaimRecord(
                claim_id=_require(c, "claim_id", path, "a claim"),
                statement=_require(c, "statement", path, "a claim"),
            )
            for c in payload.get("claims", [])
        ],
        edges=[
            SupportEdge(
                claim_id=_require(e, "claim_id", path, "an edge"),
                source_id=_require(e, "source_id", path, "an edge"),
                modality=EvidenceModality(
                    _require(e, "modality", path, "an edge")
                ),
            )
            for e in payload.get("edges", [])
        ],
    )


def load_charter(root: Path = DEFAULT_ROOT) -> AutonomousCharter:
    """Read the run's inputs from disk. Fails loudly on anything missing."""
    root = Path(root)
    required = ("run.json", "evidence.json", "charters.json")
    missing = [name for name in required if not (root / name).exists()]
    if missing:
        raise FileNotFoundError(
            f"{root} is missing {missing}; the backend runs from declared "
            "files and will not invent its own inputs"
        )

    run = _read_json(root / "run.json")
    evidence = _read_json(root / "evidence.json")
    charters_path = root / "charters.json"
    charters = _read_json(charters_path)

    # Caught here rather than by CouncilSeedRegistry, which raises correctly
    # but a long way from the file that is wrong.
    declared = [c.get("team_id") for c in charters.get("teams", [])]
    duplicates = sorted({t for t in declared if declared.count(t) > 1})
    if duplicates:
        raise ValueError(
            f"charters.json declares {duplicates} more than once; a team "
            "speaks with one voice or its seeds cannot be attributed"
        )

    return AutonomousCharter(
        question=run["question"],
        cycle_id=run["cycle_id"],
        max_pathways=run["max_pathways"],
        index=_index_from(evidence, root / "evidence.json"),
        sources=tuple(
            TeamSeedSource(
                SeedCharter(
                    team_id=c["team_id"],
                    claim_ids=tuple(c["claim_ids"]),
                    shape=c["shape"],
                )
            )
            for c in charters["teams"]
        ),
        tolerances={
            key: Tolerance(key, Decimal(str(spec["limit"])), spec["unit"])
            for key, spec in run.get("tolerances", {}).items()
        },
        specification=run.get("specification", {}),
        observations=run.get("observations", {}),
        uncertainties={
            key: _uncertainty_from(key, spec, root / "run.json")
            for key, spec in run.get("uncertainties", {}).items()
        },
    )


def _uncertainty_from(
    key: str, spec: Mapping[str, Any], path: Path
) -> MeasurementUncertainty:
    """One declared measurement uncertainty, every field required and named."""
    return MeasurementUncertainty(
        key=key,
        expanded=Decimal(str(_require(spec, "expanded", path, "an uncertainty"))),
        unit=_require(spec, "unit", path, "an uncertainty"),
        basis=_require(spec, "basis", path, "an uncertainty"),
    )


def render_report(charter: AutonomousCharter, result: CycleResult, date: str) -> str:
    """A day's report. Deterministic given the same inputs and date."""
    lines = [
        f"# Om autonomous cycle — {date}",
        "",
        f"Question routed: {charter.question}",
        f"Cycle: `{result.cycle_id}`  ·  kalpa bound: {charter.max_pathways}",
        "",
        "Run by the scheduler with no model in the path: no inference, no "
        "network, no randomness. Regenerating this report from the same files "
        "produces the same bytes.",
        "",
        "## Result",
        "",
        f"- generated: {len(result.generation.pathways)}",
        f"- admitted: {len(result.admitted)}",
        f"- quarantined: {len(result.quarantined)}",
        f"- verified: {len(result.verifications)}",
        f"- observed but unmeasured: {len(result.unobserved)}",
        f"- errored: {len(result.errored)}",
        "",
    ]

    if result.admitted:
        lines += ["## Admitted pathways", ""]
        for pathway in result.admitted:
            sources = tuple(pathway.assumptions[0].source_ids) if pathway.assumptions else ()
            lines.append(
                f"- `{pathway.pathway_id}` — {pathway.evidence_state.name}, "
                f"sources {list(sources)}"
            )
        lines.append("")

    if result.quarantined:
        lines += ["## Held by Mahesh", ""]
        for held in result.quarantined:
            lines.append(f"- `{held.plan_id}` — {', '.join(held.hazards)}")
        lines.append("")

    if result.verifications:
        lines += ["## Measured by Vishnu", ""]
        for pathway_id, verification in sorted(result.verifications.items()):
            # Three outcomes, not two. `passed else "deviation"` printed
            # "deviation" for a pathway nothing measured -- the conflation the
            # rest of the project refuses everywhere else, arriving through
            # the one surface a person actually reads.
            if verification.passed:
                verdict = "within tolerance"
                if verification.uncertainty_undeclared:
                    verdict += (
                        " — measurement uncertainty undeclared for "
                        + ", ".join(verification.uncertainty_undeclared)
                        + ", judged as if zero"
                    )
            elif verification.exceeded:
                verdict = "deviation"
            elif verification.inconclusive:
                verdict = (
                    "inconclusive: "
                    + ", ".join(d.key for d in verification.inconclusive)
                    + " — the measurement uncertainty straddles the limit"
                )
            else:
                verdict = (
                    "unmeasured: "
                    + ", ".join(verification.unmeasured_keys)
                    + " — no declared tolerance, so not within one either"
                )
            lines.append(f"- `{pathway_id}` — {verdict}")
            for deviation in verification.exceeded:
                lines.append(
                    f"    - {deviation.key}: |{deviation.expected} − "
                    f"{deviation.observed}| = {deviation.magnitude} "
                    f"> {deviation.tolerance.limit} {deviation.tolerance.unit}"
                )
        lines.append("")

    if result.unobserved:
        lines += [
            "## Admitted but not measured",
            "",
            "Not measured is not verified, and not verified is not a failure.",
            "",
        ]
        lines += [f"- `{pathway_id}`" for pathway_id in result.unobserved]
        lines.append("")

    if result.errored:
        lines += [
            "## Errored — fail-closed",
            "",
            "An engine raised instead of returning a verdict. Nothing that "
            "errored at the gate was admitted or refused; nothing that errored "
            "at the verifier counts as measured.",
            "",
        ]
        lines += [
            f"- `{error.subject_id}` — {error.stage.value} raised "
            f"{error.error_type}: {error.message}"
            for error in result.errored
        ]
        lines.append("")

    if result.generation.reasons:
        lines += ["## Why anything was not generated", ""]
        # The kind leads, so a reader can count kinds without parsing prose.
        lines += [
            f"- [{reason.kind.value}] {reason}"
            for reason in result.generation.reasons
        ]
        lines.append("")

    lines += [
        "## Standing limits",
        "",
        "- Mahesh is DIGITAL_ONLY and Vishnu is NOT_GRANTED. No physical "
        "execution is authorised by this or any run.",
        "- Everything emitted is SPECULATIVE. A generator has measured "
        "nothing, so it promotes nothing.",
        "- This run added no evidence. Adding evidence to the index is the "
        "one step a model does, under review, and it did not happen here.",
        "",
    ]
    return "\n".join(lines)


def as_document(report: str) -> str:
    """The one on-disk and on-stdout form: exactly one trailing newline.

    Both output paths go through here, so they cannot drift apart. They had:
    `print(report)` appended a newline and `Path.write_text(report)` did not,
    so the written journal entry and a regenerated one differed by one byte
    and the first scheduled run of the daily cycle failed on it
    (run 36132018712, 2026-09-25T11:55:30Z).

    A POSIX text file ends with a newline, so that is the form chosen; what
    matters more is that it is chosen **once**.
    """
    return report.rstrip("\n") + "\n"


class DailyRunner:
    """Runs one cycle and writes one dated report. Nothing else."""

    def __init__(self, root: Path = DEFAULT_ROOT) -> None:
        self.root = Path(root)

    @property
    def journal(self) -> Path:
        return self.root / "journal"

    def build_cycle(self, charter: AutonomousCharter) -> TrimurtiCycle:
        return TrimurtiCycle(
            generator=PathwayGenerator(),
            gate=MaheshEngine(),
            verifier=VishnuEngine(dict(charter.tolerances), dict(charter.uncertainties)),
        )

    def run_once(self, date: str, charter: AutonomousCharter | None = None) -> str:
        """Run the cycle for `date` and return the report.

        `date` is an argument, not a clock read: a report has to be
        reproducible, and a function that reads the time cannot be compared
        against its own previous output.
        """
        date = _iso_day(date)
        charter = charter or load_charter(self.root)
        cycle = self.build_cycle(charter)
        registry = CouncilSeedRegistry(
            router=CouncilRouter(CouncilRegistry()), sources=charter.sources
        )
        seeds, seed_reasons = registry.seeds_for(charter.question, charter.index)
        result = cycle.run(
            seeds=seeds,
            kalpa=Kalpa(
                max_pathways=charter.max_pathways, cycle_id=charter.cycle_id
            ),
            specification=charter.specification,
            observations=charter.observations,
            at=date,
        )
        # Defensive, and honestly unkillable from here: `released_to` is only
        # ever set by explicit construction and this runner never sets it, so
        # no mutation of this line can turn the suite red. Kept because the
        # cost is one call and the failure it guards -- a held plan reaching
        # a later stage -- is the one this whole design exists to prevent.
        # `CycleResult` already refuses the constructible form of that error.
        result.assert_contained()
        report = render_report(charter, result, date.strip())
        if seed_reasons:
            report += "\n".join(
                ["## Team notes", ""] + [f"- {r}" for r in seed_reasons] + [""]
            )
        return report

    def write(self, date: str, report: str) -> Path:
        """Append-only: a day's report is written once and never rewritten."""
        # Checked here too: write() is reachable without run_once().
        date = _iso_day(date)
        self.journal.mkdir(parents=True, exist_ok=True)
        path = self.journal / f"{date}.md"
        if path.exists():
            raise FileExistsError(
                f"{path} already exists. The journal is append-only: a run "
                "that can revise yesterday's finding can quietly erase one."
            )
        path.write_text(as_document(report), encoding="utf-8")
        return path


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("date", help="the run date, YYYY-MM-DD")
    parser.add_argument("--root", default=str(DEFAULT_ROOT))
    parser.add_argument(
        "--write", action="store_true", help="write into the journal"
    )
    args = parser.parse_args(argv)

    runner = DailyRunner(Path(args.root))
    report = runner.run_once(args.date)
    if args.write:
        print(f"wrote {runner.write(args.date, report)}")
    else:
        # `end=""` because as_document already carries the trailing newline.
        # `print(report)` appended a second one, and that one byte failed the
        # first scheduled run -- see as_document.
        print(as_document(report), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
