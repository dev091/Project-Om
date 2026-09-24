"""The remaining guards the sweep found enforced by nothing.

Second batch against `validation/mutation-sweep-src.md`: 36 survivors across
thirteen modules, after the eight worst were pinned in
`tests/test_unenforced_guards.py`.

Two survivors in that table were **not** rules at all. `if __name__ ==
"__main__":` has a body that raises `SystemExit(main())`, which matched the
detector's "body raises" test, so two module entry points were counted as
guards and reported as unkillable survivors. A tool that reports work nobody
can do is worse than one that reports less; `scripts/mutate_guards.py` now
skips them, and the repository total is 294 guards rather than 297.

Same two habits as the first batch: pin the message, and choose the input
that would sail through cleanly without the guard.
"""

import unittest
from decimal import Decimal

from src.brahma.decomposition import LevelCharter, build_multiscale_graph
from src.brahma.schemas import (
    BrahmaResearchRequest,
    EvidenceState,
    ResearchAssumption,
)
from src.council.evidence import SourceRecord
from src.council.identifiers import derived_identifier
from src.council.operations import (
    build_initial_manifest,
    build_roster,
    execution_summary,
    record_result,
    record_start,
)
from src.council.panel import (
    MeasuredRate,
    PanelAssessment,
    Sufficiency,
    escape_rate,
    wilson_bounds,
)
from src.council.registry import CouncilRegistry
from src.council.routing_contract import ExecutionState, RoutedTask, TeamCapability
from src.mahesh.core import MaheshEngine, Quarantine
from src.om_dsl.biosynthesis import Barrier, BuildRung, RungStatus
from src.om_dsl.substrate import Mahabhuta, OriginClaim, SubstrateLevel
from src.runtime.proposer import (
    EvidenceProposal,
    ProposalGate,
    ProposalReview,
    ProposalVerdict,
)
from src.simulation.water_reference import BenchmarkValidationError, evaluate
from src.trimurti.autonomy import AutonomousCharter

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHA40 = "a" * 40


class Refusal:
    def refuses(self, phrase, callable_, *args, exception=ValueError, **kwargs):
        with self.assertRaises(exception) as caught:
            callable_(*args, **kwargs)
        self.assertIn(phrase, str(caught.exception))


class OperationsGuardsTests(Refusal, unittest.TestCase):
    """`src/council/operations.py` — 8 of 28 guards were unenforced."""

    CREATED = "2026-09-10T12:00:00+00:00"
    STARTED = "2026-09-10T12:01:00+00:00"
    FINISHED = "2026-09-10T12:02:00+00:00"

    def setUp(self):
        self.config = CouncilRegistry(ROOT / "agents/council.yaml").config
        self.backlog = {
            team["id"]: {
                "question": f"What can {team['id']} verify?",
                "desired_outcomes": ["An evidence-backed bounded research result"],
            }
            for team in self.config["teams"]
        }
        self.manifest = build_initial_manifest(
            self.config, self.backlog, self.CREATED
        )
        self.task = self.manifest["tasks"][0]

    def started(self):
        fields = {k: self.task[k] for k in ("task_id", "agent_id", "team_id", "role")}
        fields.update(
            run_id="guard-run-1", backend="fixture", started_at=self.STARTED,
            execution_reference="fixture://run-1",
        )
        return record_start(self.manifest, **fields)

    def result(self, **overrides):
        out = {k: self.task[k] for k in ("task_id", "agent_id", "team_id", "role")}
        out.update(
            run_id="guard-run-1", backend="fixture", started_at=self.STARTED,
            finished_at=self.FINISHED, status="completed", output="a fixture result",
            provenance={
                "execution_reference": "fixture://run-1",
                "code_revision": "fixture", "sources": ["tests/"],
            },
        )
        out.update(overrides)
        return out

    def test_an_identifier_must_match_the_declared_shape(self):
        config = {**self.config, "standard_roles": ["not a role!"]}
        self.refuses("invalid role", build_roster, config)

    def test_a_roster_needs_at_least_one_team(self):
        for teams in ([], None, {}):
            with self.subTest(teams=teams):
                self.refuses(
                    "must be a nonempty list", build_roster,
                    {**self.config, "teams": teams},
                )

    def test_duplicate_task_ids_are_refused(self):
        broken = {**self.manifest, "tasks": list(self.manifest["tasks"]) + [self.task]}
        self.refuses("duplicate task IDs", record_start, broken,
                     **{k: self.task[k] for k in
                        ("task_id", "agent_id", "team_id", "role")},
                     run_id="r", backend="b", started_at=self.STARTED,
                     execution_reference="x://1")

    def test_duplicate_agent_ids_are_refused(self):
        broken = {
            **self.manifest,
            "roster": list(self.manifest["roster"]) + [self.manifest["roster"][0]],
        }
        self.refuses("duplicate agent IDs", record_start, broken,
                     **{k: self.task[k] for k in
                        ("task_id", "agent_id", "team_id", "role")},
                     run_id="r", backend="b", started_at=self.STARTED,
                     execution_reference="x://1")

    def test_a_task_whose_identity_left_the_roster_is_refused(self):
        """The roster is the record of who exists. A task pointing at nobody
        cannot be attributed, however well-formed it looks."""
        broken = {
            **self.manifest,
            "roster": [
                {**a, "role": "reassigned"} if a["agent_id"] == self.task["agent_id"]
                else a
                for a in self.manifest["roster"]
            ],
        }
        self.refuses("does not match defined roster", record_start, broken,
                     **{k: self.task[k] for k in
                        ("task_id", "agent_id", "team_id", "role")},
                     run_id="r", backend="b", started_at=self.STARTED,
                     execution_reference="x://1")

    def test_a_result_status_must_be_terminal(self):
        started = self.started()
        for status in ("running", "queued", "partial"):
            with self.subTest(status=status):
                self.refuses(
                    "must be completed or failed", record_result, started,
                    self.result(status=status),
                )

    def test_partial_output_on_a_failure_must_be_text(self):
        started = self.started()
        self.refuses(
            "partial output must be text", record_result, started,
            self.result(status="failed", error="it broke", output={"not": "text"}),
        )

    def test_an_unknown_task_status_is_refused(self):
        broken = {
            **self.manifest,
            "tasks": [{**self.task, "status": "half-done"}],
        }
        self.refuses("unknown task status", execution_summary, broken)


class OptionalTextGuardsTests(Refusal, unittest.TestCase):
    """The same one-line guard in two modules, neither enforced."""

    def test_an_evidence_optional_field_must_be_a_string(self):
        self.refuses(
            "must be a string", SourceRecord, source_id="SRC:A:B:v1",
            citation="c", locator=123,
        )

    def test_a_schema_optional_field_must_be_a_string(self):
        self.refuses(
            "must be a string", ResearchAssumption, statement="s",
            critical=False, rationale=123,
        )


class PanelGuardsTests(Refusal, unittest.TestCase):
    """`src/council/panel.py` — 4 of 15 guards were unenforced."""

    def test_a_fractional_count_is_not_a_count(self):
        self.refuses("must be integer counts", wilson_bounds, 1.0, 10)
        self.refuses("must be integer counts", wilson_bounds, 1, 10.0)

    def test_an_assessment_sufficiency_must_be_typed(self):
        self.refuses(
            "must be a Sufficiency member", PanelAssessment, checkers=1,
            target=0.05, sufficiency="unmeasured", detail="x",
        )

    def test_an_escape_rate_needs_probabilities(self):
        for q, rho in ((1.5, 0.5), (-0.1, 0.5), (0.45, 1.5), (0.45, -0.1)):
            with self.subTest(q=q, rho=rho):
                self.refuses("is not a probability", escape_rate, q, 4, rho)

    def test_an_escape_rate_needs_at_least_one_checker(self):
        for checkers in (0, -1, True, 2.0):
            with self.subTest(checkers=checkers):
                self.refuses(
                    "positive integer count", escape_rate, 0.45, checkers, 0.5
                )


class RoutingContractGuardsTests(Refusal, unittest.TestCase):
    """`src/council/routing_contract.py` — 2 of 13 guards were unenforced."""

    def task(self, **overrides):
        fields = dict(
            task_id="TSK:1", source_revision=SHA40, team_id="quantum_information",
            role="theorist", scope="scope", inputs=("a",),
            evidence_requirements=("SRC:A:B:v1",), state=ExecutionState.DECLARED,
        )
        fields.update(overrides)
        return RoutedTask(**fields)

    def test_a_state_must_be_typed(self):
        """A string that spells a state is not one -- the whole point of the
        contract is that states are not substitutable."""
        self.refuses("must be an ExecutionState member", self.task, state="DECLARED")

    def test_a_run_count_must_be_a_non_negative_int(self):
        for name in ("completed_runs", "distinct_runtimes", "validated_runs"):
            for value in (-1, 1.0, True):
                with self.subTest(field=name, value=value):
                    self.refuses(
                        "must be a non-negative int", TeamCapability,
                        team_id="quantum_information", declared=True,
                        routable=True, executable=True, **{name: value},
                    )


class MaheshGuardsTests(Refusal, unittest.TestCase):
    """`src/mahesh/core.py` — 4 of 12 guards were unenforced."""

    def test_a_quarantine_must_identify_what_it_holds(self):
        self.refuses(
            "must carry an identifier", Quarantine, plan_id="   ",
            reason="unbounded growth", hazards=("growth",), plan={},
        )

    def test_a_bare_string_is_not_a_list_of_learned_modes(self):
        self.refuses(
            "must be a sequence of modes", MaheshEngine,
            learned_growth_modes="unbounded",
        )

    def test_an_observed_breach_must_name_a_mode(self):
        self.refuses(
            "must name a growth mode", MaheshEngine().observe_breach,
            "PLAN:1", "   ", "2026-09-24",
        )

    def test_a_learned_hazard_must_name_a_mode(self):
        self.refuses(
            "must name a growth mode", MaheshEngine().learn_growth_mode,
            "   ", "2026-09-24",
        )


class ProposerGuardsTests(Refusal, unittest.TestCase):
    """`src/runtime/proposer.py` — 3 of 11 guards were unenforced.

    One of these had a test that passed for the wrong reason: iterating a
    bare string yields characters, each of which fails the *element* type
    check with the same `ValueError`, so `assertRaises` was satisfied while
    the sequence guard stayed unpinned.
    """

    def proposal(self):
        return EvidenceProposal(
            claim_id="CLM:A:B:v1", statement="s",
            source_ids=("SRC:A:B:v1",), proposed_by="hermes-agent",
        )

    def index(self):
        from src.council.evidence import EvidenceIndex

        return EvidenceIndex(sources=[], claims=[], edges=[])

    def test_a_verdict_must_be_typed(self):
        self.refuses(
            "must be a ProposalVerdict member", ProposalReview,
            self.proposal(), "refused", "a reason",
        )

    def test_review_takes_a_typed_proposal(self):
        gate = ProposalGate(self.index())
        self.refuses("takes an EvidenceProposal", gate.review, "CLM:A:B:v1")

    def test_a_bare_string_is_not_a_list_of_proposals(self):
        """Pinned by message. Without the guard the string is iterated and
        each character fails the element check -- same exception, wrong
        rule, and a bare assertRaises cannot tell."""
        gate = ProposalGate(self.index())
        self.refuses(
            "must be a sequence of EvidenceProposal", gate.review_all, "CLM:A:B:v1"
        )


class WaterReferenceGuardsTests(Refusal, unittest.TestCase):
    """`src/simulation/water_reference.py` — 3 of 9 guards were unenforced."""

    def manifest(self):
        from src.simulation.water_reference import load_manifest

        return load_manifest()

    def test_a_manifest_must_be_an_object(self):
        for value in ("a manifest", [1, 2], 3):
            with self.subTest(value=value):
                self.refuses(
                    "must be an object", evaluate, value,
                    exception=BenchmarkValidationError,
                )

    def test_a_negative_amount_is_refused(self):
        import copy

        broken = copy.deepcopy(self.manifest())
        broken["inputs"]["hydrogen_mol"] = "-1"
        self.refuses(
            "cannot be negative", evaluate, broken,
            exception=BenchmarkValidationError,
        )

    def test_the_accounting_guard_is_unreachable_and_stays_anyway(self):
        """`not all(checks.values())` cannot fail for any accepted manifest,
        and the reason is arithmetic rather than a failure of imagination.

        An earlier guard pins `target_water_mol` to exactly one mole, and
        `_same` pins every molar mass and the formation enthalpy. With
        `extent = 1` and the constants fixed:

          hydrogen_out = 2*extent + 2*(h2 - extent) = 2*h2 = hydrogen_in
          oxygen_out   = extent + 2*(o2 - extent/2) = 2*o2 = oxygen_in

        -- algebraic identities in `h2` and `o2`, true for any feed. The mass
        residual and the enthalpy error both reduce to constants times
        `extent`, which is 1. All four checks are therefore determined, and
        nothing a caller supplies can move them.

        It is kept rather than deleted, unlike the unreachable duplicate in
        `generation.py`. That one restated a type check two lines above it;
        this one is a different kind of check standing behind a *value*
        constraint, and it becomes live the moment anyone relaxes the
        one-mole rule. Deleting it would remove the net exactly when it
        starts holding weight.
        """
        self.refuses(
            "exactly one mole", evaluate,
            {**self.manifest(),
             "inputs": {"hydrogen_mol": "2", "oxygen_mol": "1",
                        "target_water_mol": "2"}},
            exception=BenchmarkValidationError,
        )
        self.assertIn("outputs", evaluate(self.manifest()))


class AutonomyGuardsTests(Refusal, unittest.TestCase):
    """`src/trimurti/autonomy.py` — 1 real guard was unenforced.

    The second "survivor" was `if __name__ == "__main__":`, a module entry
    point that no unit test can pin.
    """

    def test_a_run_needs_a_question(self):
        for question in ("", "   ", None):
            with self.subTest(question=question):
                self.refuses(
                    "needs a question to route", AutonomousCharter,
                    question=question, cycle_id="C", max_pathways=1, index=None,
                    sources=(), tolerances={}, specification={}, observations={},
                )


class IdentifierGuardsTests(Refusal, unittest.TestCase):
    def test_an_unknown_prefix_cannot_derive_an_identifier(self):
        self.refuses("unknown identifier prefix", derived_identifier, "ZZZ", "a")


class SubstrateGuardsTests(Refusal, unittest.TestCase):
    """`src/om_dsl/substrate.py` — 3 of 7 guards were unenforced."""

    def level(self, **overrides):
        from src.om_dsl.substrate import LIFE_PRECONDITIONS

        example = SubstrateLevel(
            element=Mahabhuta.AKASHA,
            measures=list(__import__(
                "src.brahma.resources", fromlist=["QuantityKind"]
            ).QuantityKind)[0],
            tanmatra="sound",
            note="a declared level",
        )
        fields = {f.name: getattr(example, f.name)
                  for f in example.__dataclass_fields__.values()}
        fields.update(overrides)
        return SubstrateLevel(**fields)

    def test_an_element_must_be_a_mahabhuta(self):
        self.refuses("must be a Mahabhuta member", self.level, element="akasha")

    def test_a_level_text_field_must_be_non_empty(self):
        for field in ("tanmatra", "note"):
            with self.subTest(field=field):
                self.refuses("must be a non-empty string", self.level,
                             **{field: "  "})


class OriginClaimGuardsTests(Refusal, unittest.TestCase):
    """`src/om_dsl/substrate.py` line 186 -- a second class with the same
    guard text, which is why reading rather than sweeping misses one."""

    def claim(self, **overrides):
        fields = dict(
            claim_id="CLM:LIFE:PRECONDITION:v1",
            statement="a solvent phase is required",
            grade=EvidenceState.SPECULATIVE,
            basis="stated, not demonstrated",
        )
        fields.update(overrides)
        return OriginClaim(**fields)

    def test_a_claim_text_field_must_be_non_empty(self):
        for field in ("claim_id", "statement", "basis"):
            with self.subTest(field=field):
                self.refuses(
                    "must be a non-empty string", self.claim, **{field: "   "}
                )

    def test_a_complete_claim_is_accepted(self):
        self.assertEqual(self.claim().grade, EvidenceState.SPECULATIVE)


class BiosynthesisGuardsTests(Refusal, unittest.TestCase):
    """`src/om_dsl/biosynthesis.py` — 2 of 7 guards were unenforced."""

    def status(self, **overrides):
        fields = dict(
            rung=BuildRung.THICK_TISSUE,
            grade=EvidenceState.ENGINEERING_FEASIBLE,
            barrier=Barrier.TRANSPORT,
            finding="vascularisation is unsolved beyond a few hundred microns",
            source_ids=(),
        )
        fields.update(overrides)
        return RungStatus(**fields)

    def test_every_rung_states_its_finding(self):
        for finding in ("", "   ", None):
            with self.subTest(finding=finding):
                self.refuses("states its finding", self.status, finding=finding)

    def test_a_bare_string_is_not_a_list_of_sources(self):
        self.refuses(
            "source_ids must be a sequence", self.status,
            source_ids="SRC:A:B:v1",
        )


class DecompositionGuardsTests(Refusal, unittest.TestCase):
    """`src/brahma/decomposition.py` — 3 of 7 guards were unenforced."""

    def request(self):
        return BrahmaResearchRequest(
            intent="produce water", target_name="water",
            required_properties={}, constraints={},
        )

    def test_a_charter_names_the_claiming_team(self):
        for team_id in ("", "   ", None):
            with self.subTest(team_id=team_id):
                self.refuses(
                    "names the team that claims", LevelCharter,
                    level="molecular", claim_id="CLM:A:B:v1", team_id=team_id,
                )

    def test_a_bare_string_is_not_a_list_of_charters(self):
        self.refuses(
            "must be a sequence of LevelCharter", build_multiscale_graph,
            self.request(), charters="molecular",
        )

    def test_every_charter_must_be_typed(self):
        """Reached only with an index attached: a charter list with no index
        is refused earlier, and that refusal is a different rule."""
        from src.council.evidence import EvidenceIndex

        self.refuses(
            "must be a LevelCharter record", build_multiscale_graph,
            self.request(), index=EvidenceIndex(sources=[], claims=[], edges=[]),
            charters=["molecular"],
        )


if __name__ == "__main__":
    unittest.main()
