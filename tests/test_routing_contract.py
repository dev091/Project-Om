import unittest

import yaml

from src.council.registry import CouncilRegistry
from src.council.router import CouncilRouter
from src.council.routing_contract import (
    REASON_REQUIRED,
    RUN_REQUIRED,
    UNDECLARED_OBSERVED_TEAMS,
    ExecutionState,
    RoutedTask,
    TeamCapability,
    UndeclaredTeamError,
    check_team_id,
    rank,
)

REVISION = "117a6f73d796ddab051315736a0f6e01173fac47"
GATES = ("metrology_verification", "safety_ethics_governance")


def routed(**overrides):
    base = dict(
        task_id="T:demo:v1",
        source_revision=REVISION,
        team_id="chemistry_molecular",
        role="computational_scientist",
        scope="bounded analytical check",
        inputs=("benchmarks/water_reference.json",),
        evidence_requirements=("primary source per quantitative claim",),
        state=ExecutionState.DECLARED,
    )
    base.update(overrides)
    return RoutedTask(**base)


class ExecutionStateTests(unittest.TestCase):
    """The states must not be substitutable. This is the whole point."""

    def test_declared_is_not_executed(self):
        self.assertNotEqual(ExecutionState.DECLARED, ExecutionState.EXECUTED)
        self.assertFalse(ExecutionState.DECLARED.is_evidence_of_execution)
        self.assertFalse(ExecutionState.ROUTABLE.is_evidence_of_execution)
        self.assertFalse(ExecutionState.EXECUTABLE.is_evidence_of_execution)
        self.assertTrue(ExecutionState.EXECUTED.is_evidence_of_execution)

    def test_states_are_not_orderable_by_accident(self):
        """No __lt__: comparing states must be an explicit, deliberate act."""
        with self.assertRaises(TypeError):
            ExecutionState.DECLARED < ExecutionState.EXECUTED  # noqa: B015

    def test_states_do_not_compare_equal_to_strings_or_ints(self):
        """Plain Enum, not str/IntEnum -- 'declared' must not equal DECLARED."""
        self.assertNotEqual(ExecutionState.DECLARED, "declared")
        self.assertNotEqual(ExecutionState.EXECUTED, 3)
        self.assertNotEqual(ExecutionState.EXECUTED, True)

    def test_rank_is_explicit_and_refuses_terminal_states(self):
        self.assertLess(rank(ExecutionState.DECLARED), rank(ExecutionState.EXECUTED))
        self.assertLess(rank(ExecutionState.EXECUTED), rank(ExecutionState.VALIDATED))
        for terminal in (
            ExecutionState.NOT_EXECUTED,
            ExecutionState.UNPROVISIONED,
            ExecutionState.FAILED,
        ):
            with self.subTest(state=terminal), self.assertRaises(ValueError):
                rank(terminal)


class RoutedTaskTests(unittest.TestCase):
    def test_a_non_execution_must_carry_a_reason(self):
        for state in sorted(REASON_REQUIRED, key=lambda s: s.name):
            with self.subTest(state=state.name):
                with self.assertRaises(ValueError) as caught:
                    routed(state=state)
                self.assertIn("requires a reason", str(caught.exception))
                # Whitespace is not a reason. M06 (dropping .strip() from
                # the emptiness check) survived until this case existed.
                for blank in ("   ", "\t", "\n"):
                    with self.assertRaises(ValueError) as blank_caught:
                        routed(state=state, reason=blank)
                    self.assertIn("requires a reason", str(blank_caught.exception))
                # With a real reason it constructs.
                self.assertEqual(
                    routed(state=state, reason="no runtime provisioned").state, state
                )

    def test_a_claimed_run_requires_a_distinct_runtime_and_an_output(self):
        for state in sorted(RUN_REQUIRED, key=lambda s: s.name):
            with self.subTest(state=state.name):
                with self.assertRaises(ValueError) as caught:
                    routed(state=state, output_artifact="a.json")
                self.assertIn("runtime_identity", str(caught.exception))
                with self.assertRaises(ValueError) as caught:
                    routed(state=state, runtime_identity="/root/run-1")
                self.assertIn("output_artifact", str(caught.exception))

    def test_a_team_name_is_not_a_runtime_identity(self):
        with self.assertRaises(ValueError) as caught:
            routed(
                state=ExecutionState.EXECUTED,
                runtime_identity="chemistry_molecular",
                output_artifact="a.json",
            )
        self.assertIn("distinct from team_id", str(caught.exception))

    def test_a_non_run_state_must_not_carry_a_runtime_identity(self):
        with self.assertRaises(ValueError) as caught:
            routed(state=ExecutionState.DECLARED, runtime_identity="/root/run-1")
        self.assertIn("must not", str(caught.exception))

    def test_source_revision_must_be_an_exact_commit(self):
        for bad in ("main", "117a6f7", REVISION.upper(), REVISION + "0", ""):
            with self.subTest(revision=bad), self.assertRaises(ValueError):
                routed(source_revision=bad)

    def test_inputs_must_not_be_a_bare_string(self):
        with self.assertRaises(ValueError) as caught:
            routed(inputs="benchmarks/water_reference.json")
        self.assertIn("not a bare string", str(caught.exception))
        # And the empty string must not silently degrade to "no inputs".
        with self.assertRaises(ValueError):
            routed(inputs="")

    def test_duplicate_inputs_are_refused(self):
        """Two references to one file is a record error, not two inputs."""
        with self.assertRaises(ValueError) as caught:
            routed(inputs=("benchmarks/water.json", "benchmarks/water.json"))
        self.assertIn("duplicates", str(caught.exception))
        # Whitespace around a duplicate must not smuggle it past the check.
        with self.assertRaises(ValueError):
            routed(inputs=("benchmarks/water.json", "  benchmarks/water.json  "))

    def test_a_blank_entry_is_refused_rather_than_kept(self):
        """Pins _text() itself: blank is not a value, at every field."""
        for blank in ("", "   ", "\t"):
            with self.subTest(blank=repr(blank)):
                with self.assertRaises(ValueError):
                    routed(inputs=("benchmarks/water.json", blank))
                with self.assertRaises(ValueError):
                    routed(task_id=blank)
                with self.assertRaises(ValueError):
                    routed(scope=blank)
                with self.assertRaises(ValueError):
                    routed(evidence_requirements=(blank,))

    def test_ran_is_false_for_everything_that_did_not_run(self):
        self.assertFalse(routed().ran)
        self.assertFalse(
            routed(state=ExecutionState.UNPROVISIONED, reason="no backend").ran
        )
        self.assertTrue(
            routed(
                state=ExecutionState.EXECUTED,
                runtime_identity="/root/qft_pi_cycle",
                output_artifact="report.md",
            ).ran
        )


class TeamCapabilityTests(unittest.TestCase):
    def test_declared_alone_never_reads_as_executed(self):
        team = TeamCapability(
            team_id="quantum_information", declared=True, routable=False, executable=False
        )
        self.assertIs(team.state(), ExecutionState.DECLARED)
        self.assertFalse(team.state().is_evidence_of_execution)

    def test_completed_runs_without_a_distinct_runtime_are_not_execution(self):
        """A completed count with no runtime is a bookkeeping entry, not a run."""
        team = TeamCapability(
            team_id="biophysics_biosystems",
            declared=True,
            routable=True,
            executable=True,
            completed_runs=8,
            distinct_runtimes=0,
        )
        self.assertIs(team.state(), ExecutionState.EXECUTABLE)

    def test_execution_requires_both_a_run_and_a_runtime(self):
        team = TeamCapability(
            team_id="quantum_foundations_qft",
            declared=True,
            routable=True,
            executable=True,
            completed_runs=8,
            distinct_runtimes=8,
        )
        self.assertIs(team.state(), ExecutionState.EXECUTED)

    def test_validation_outranks_execution(self):
        team = TeamCapability(
            team_id="metrology_verification",
            declared=True,
            routable=True,
            executable=True,
            completed_runs=65,
            distinct_runtimes=69,
            validated_runs=1,
        )
        self.assertIs(team.state(), ExecutionState.VALIDATED)


class DomainRoutingTests(unittest.TestCase):
    """Routing must reach the actual domain, not just the mandatory gates."""

    @classmethod
    def setUpClass(cls):
        cls.registry = CouncilRegistry()
        cls.router = CouncilRouter(cls.registry)

    def test_each_domain_claim_reaches_its_own_team(self):
        cases = (
            ("does this quantum field decoherence bound hold?", "quantum_foundations_qft"),
            ("what is the reaction enthalpy of this compound?", "chemistry_molecular"),
            ("does this protein remain stable in the cell?", "biophysics_biosystems"),
            ("is this ceramic crystal phase stable?", "materials_condensed_matter"),
            ("what is the isotope inventory of this nucleus?", "particle_nuclear_atomic"),
            ("can a qubit hamiltonian simulation help here?", "quantum_information"),
            ("what entropy and heat accounting applies?", "thermo_energy_statistical"),
            ("which numerical simulation method converges?", "scientific_computing"),
            ("how would we fabricate and assemble this?", "fabrication_robotics_control"),
        )
        for question, expected in cases:
            with self.subTest(team=expected):
                self.assertIn(expected, self.router.route(question))

    def test_the_gates_are_always_added(self):
        for question in ("a chemistry question", "an unrecognised question"):
            with self.subTest(question=question):
                selected = self.router.route(question)
                for gate in GATES:
                    self.assertIn(gate, selected)

    def test_the_gates_are_not_a_substitute_for_domain_expertise(self):
        """A chemistry claim must reach chemistry, not the gates alone.

        This is the failure that matters: mandatory review teams appearing on
        every task can make it look as though every task was covered, when the
        domain specialist was never selected at all.
        """
        selected = self.router.route("what is the reaction enthalpy of this compound?")
        self.assertIn("chemistry_molecular", selected)
        self.assertNotEqual(set(selected), set(GATES))
        domain_only = [team for team in selected if team not in GATES]
        self.assertTrue(domain_only, "no domain team was selected")

    def test_an_unrecognised_question_falls_back_to_broad_intake(self):
        selected = self.router.route("zzzz qqqq no keyword here")
        declared = {team["id"] for team in self.registry.teams}
        self.assertEqual(set(selected) & declared, declared)

    def test_routing_returns_declared_teams_only(self):
        declared = {team["id"] for team in self.registry.teams}
        for question in ("quantum", "chemistry", "biology", "zzz"):
            with self.subTest(question=question):
                self.assertLessEqual(set(self.router.route(question)), declared)


class RegistryExecutionConsistencyTests(unittest.TestCase):
    """Every team that has executed must be declared in the registry.

    Measured against research/operations/state.json (the manifest of record),
    `systems_control_engineering` had a completed run under runtime
    /root/c51_brahma_readiness while absent from agents/council.yaml. A team
    that can run without being registered means the registry is not
    authoritative over execution, and an audit of it would miss that team.
    """

    #: Teams observed in the operational records at manifest revision 410.
    OBSERVED = (
        "ai_for_science",
        "biophysics_biosystems",
        "chemistry_molecular",
        "epistemology_frontier",
        "fabrication_robotics_control",
        "materials_condensed_matter",
        "metrology_verification",
        "particle_nuclear_atomic",
        "quantum_foundations_qft",
        "quantum_information",
        "safety_ethics_governance",
        "scientific_computing",
        "systems_control_engineering",
        "thermo_energy_statistical",
    )

    def test_the_undeclared_set_is_exactly_what_the_records_show(self):
        """Pin the gap. It must not grow, and it must not be quietly closed.

        If a team is added to agents/council.yaml this fails and the pin in
        UNDECLARED_OBSERVED_TEAMS has to be updated deliberately. If another
        undeclared team starts executing, it fails too.
        """
        declared = {team["id"] for team in CouncilRegistry().teams}
        undeclared = set(self.OBSERVED) - declared
        self.assertEqual(
            undeclared,
            set(UNDECLARED_OBSERVED_TEAMS),
            "the set of teams executing without a registry entry has changed",
        )

    def test_the_gap_is_recorded_rather_than_asserted_away(self):
        """systems_control_engineering ran; the registry still does not know it."""
        declared = {team["id"] for team in CouncilRegistry().teams}
        self.assertNotIn("systems_control_engineering", declared)
        self.assertIn("systems_control_engineering", UNDECLARED_OBSERVED_TEAMS)

    def test_a_declared_team_is_accountable(self):
        declared = {team["id"] for team in CouncilRegistry().teams}
        for team_id in sorted(declared):
            with self.subTest(team=team_id):
                self.assertEqual(check_team_id(team_id, declared), team_id)

    def test_a_recorded_historical_team_is_accountable(self):
        declared = {team["id"] for team in CouncilRegistry().teams}
        self.assertEqual(
            check_team_id("systems_control_engineering", declared),
            "systems_control_engineering",
        )

    def test_a_newly_minted_team_id_is_refused(self):
        """The known gap is not a licence to add to it."""
        declared = {team["id"] for team in CouncilRegistry().teams}
        for minted in ("quantum_gravity_division", "systems_control", "chemistry"):
            with self.subTest(team=minted):
                with self.assertRaises(UndeclaredTeamError) as caught:
                    check_team_id(minted, declared)
                self.assertIn("not declared", str(caught.exception))

    def test_an_empty_team_id_is_refused_rather_than_defaulted(self):
        declared = {team["id"] for team in CouncilRegistry().teams}
        for bad in ("", "   "):
            with self.subTest(team_id=repr(bad)), self.assertRaises(ValueError):
                check_team_id(bad, declared)

    def test_every_declared_team_is_routable(self):
        declared = {team["id"] for team in CouncilRegistry().teams}
        routable = set(CouncilRouter.KEYWORDS)
        self.assertEqual(
            sorted(declared - routable),
            [],
            "declared teams with no routing keywords cannot be selected by domain",
        )

    def test_council_yaml_parses_and_every_team_has_an_id(self):
        with open("agents/council.yaml", encoding="utf-8") as handle:
            config = yaml.safe_load(handle)
        for team in config["teams"]:
            self.assertTrue(team.get("id"), f"team without an id: {team}")


if __name__ == "__main__":
    unittest.main()
