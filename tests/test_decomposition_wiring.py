"""The evidence-resolution machinery, reached from the production path.

`decomposition.py` grew `LevelCharter` and `resolved_levels()`, and
`BrahmaEngine.plan()` called `build_multiscale_graph(request)` with neither
an index nor a charter. The machinery was reachable only from its own tests,
so the Phase 1 gate -- "populate decomposition nodes from evidence-backed
domain adapters rather than unresolved placeholders" -- stayed open while
the code to close it sat unused.

Two rules survive the wiring, and both are load-bearing:

  An unevidenced blueprint must fingerprint byte-identically to before, or
  the provenance of every blueprint made without evidence moves.

  A resolved node stays SPECULATIVE. Resolving a level is linkage -- it now
  cites a claim and a source -- which is a different and lesser thing than
  having been demonstrated.
"""

import unittest

from src.brahma.core import BrahmaEngine
from src.brahma.decomposition import LevelCharter, resolved_levels
from src.brahma.schemas import BrahmaResearchRequest, EvidenceState
from src.council.evidence import (
    ClaimRecord,
    EvidenceIndex,
    EvidenceModality,
    SourceRecord,
    SupportEdge,
)
from src.council.registry import CouncilRegistry
from src.council.router import CouncilRouter
from src.council.seeds import (
    CouncilSeedRegistry,
    SeedCharter,
    TeamSeedSource,
    level_charters_for,
)

#: Recorded from `BrahmaEngine('rev').plan(request())` *before* this wiring
#: existed. A fingerprint pinned after the change would prove nothing.
BASELINE_FINGERPRINT = (
    "eb08a738e08a0cc40074208a350ca637c73804b597b4951946d09ddb8939a49c"
)

MOLECULAR = "CLM:WAT:MOLECULAR:v1"
ORPHAN = "CLM:WAT:ORPHAN:v1"


def request():
    return BrahmaResearchRequest(
        intent="produce one mole of liquid water, digitally",
        target_name="water",
        required_properties={"formula": "H2O"},
        constraints={"scope": "digital only"},
    )


def index():
    return EvidenceIndex(
        sources=[
            SourceRecord(
                source_id="SRC:WAT:PNA:PERIODIC:v1", citation="IUPAC atomic weights"
            )
        ],
        claims=[
            ClaimRecord(
                claim_id=MOLECULAR,
                statement="water is one oxygen and two hydrogen atoms covalently bound",
            )
        ],
        edges=[
            SupportEdge(
                claim_id=MOLECULAR,
                source_id="SRC:WAT:PNA:PERIODIC:v1",
                modality=EvidenceModality.CALCULATION,
            )
        ],
    )


def charter(level="molecular", claim_id=MOLECULAR, team="chemistry_molecular"):
    return LevelCharter(level=level, claim_id=claim_id, team_id=team)


def registry():
    return CouncilSeedRegistry(
        CouncilRouter(CouncilRegistry()),
        [
            TeamSeedSource(
                SeedCharter(
                    team_id="chemistry_molecular",
                    claim_ids=(MOLECULAR,),
                    shape="molecular composition",
                )
            )
        ],
    )


class TheProductionPathReachesTheEvidenceTests(unittest.TestCase):
    def graph(self, **kwargs):
        return BrahmaEngine("rev", **kwargs).plan(request()).decomposition_graph

    def test_a_chartered_level_is_resolved_through_plan(self):
        nodes = self.graph(evidence_index=index(), level_charters=[charter()])
        molecular = next(n for n in nodes if n.level == "molecular")
        self.assertEqual(molecular.properties["status"], "RESOLVED")
        self.assertEqual(molecular.properties["claim_id"], MOLECULAR)

    def test_the_blueprint_reports_which_levels_resolved(self):
        nodes = self.graph(evidence_index=index(), level_charters=[charter()])
        self.assertEqual(resolved_levels(nodes), ("molecular",))

    def test_an_unchartered_level_is_still_unresolved(self):
        nodes = self.graph(evidence_index=index(), level_charters=[charter()])
        for node in nodes[1:]:
            if node.level != "molecular":
                with self.subTest(level=node.level):
                    self.assertEqual(node.name, "UNRESOLVED")

    def test_an_index_without_charters_resolves_nothing(self):
        """An index is evidence available, not evidence claimed."""
        self.assertEqual(resolved_levels(self.graph(evidence_index=index())), ())


class NothingMovesWithoutEvidenceTests(unittest.TestCase):
    def test_an_unevidenced_blueprint_keeps_its_recorded_fingerprint(self):
        self.assertEqual(
            BrahmaEngine("rev").plan(request()).provenance_fingerprint,
            BASELINE_FINGERPRINT,
        )

    def test_every_level_is_still_unresolved_without_an_index(self):
        nodes = BrahmaEngine("rev").plan(request()).decomposition_graph
        for node in nodes[1:]:
            with self.subTest(level=node.level):
                self.assertEqual(node.properties["status"], "RESEARCH_REQUIRED")


class ChartersWithoutAnIndexAreRefusedEarlyTests(unittest.TestCase):
    def test_the_refusal_happens_at_construction_not_at_plan(self):
        """A kernel that accepts them and resolves nothing is worse."""
        with self.assertRaises(ValueError) as caught:
            BrahmaEngine("rev", level_charters=[charter()])
        self.assertIn("no evidence index", str(caught.exception))

    def test_a_kernel_with_neither_is_fine(self):
        self.assertEqual(BrahmaEngine("rev").level_charters, ())

    def test_a_bare_string_is_not_a_list_of_charters(self):
        with self.assertRaises(ValueError) as caught:
            BrahmaEngine("rev", evidence_index=index(), level_charters="molecular")
        self.assertIn("sequence of LevelCharter", str(caught.exception))


class ResolvedIsNotDemonstratedTests(unittest.TestCase):
    def test_a_resolved_node_is_not_promoted(self):
        nodes = (
            BrahmaEngine("rev", evidence_index=index(), level_charters=[charter()])
            .plan(request())
            .decomposition_graph
        )
        for node in nodes:
            with self.subTest(level=node.level):
                self.assertIs(node.evidence_state, EvidenceState.SPECULATIVE)

    def test_the_blueprint_itself_stays_speculative(self):
        blueprint = BrahmaEngine(
            "rev", evidence_index=index(), level_charters=[charter()]
        ).plan(request())
        self.assertIs(blueprint.evidence_state, EvidenceState.SPECULATIVE)


class OwnershipIsLookedUpNotGuessedTests(unittest.TestCase):
    """The level->claim mapping is declared; the team is looked up."""

    def test_a_charter_is_attributed_to_the_owning_team(self):
        charters = level_charters_for(registry(), {"molecular": MOLECULAR})
        self.assertEqual(len(charters), 1)
        self.assertEqual(charters[0].team_id, "chemistry_molecular")
        self.assertEqual(charters[0].level, "molecular")

    def test_a_claim_no_declared_team_owns_cannot_charter_a_level(self):
        with self.assertRaises(ValueError) as caught:
            level_charters_for(registry(), {"molecular": ORPHAN})
        self.assertIn("no declared team owns", str(caught.exception))

    def test_an_empty_mapping_charters_nothing(self):
        """A claim whose statement mentions a level does not describe it."""
        self.assertEqual(level_charters_for(registry(), {}), ())

    def test_a_derived_charter_resolves_through_the_engine(self):
        charters = level_charters_for(registry(), {"molecular": MOLECULAR})
        nodes = (
            BrahmaEngine("rev", evidence_index=index(), level_charters=charters)
            .plan(request())
            .decomposition_graph
        )
        self.assertEqual(resolved_levels(nodes), ("molecular",))

    def test_a_malformed_level_is_still_refused_by_the_charter(self):
        with self.assertRaises(ValueError):
            level_charters_for(registry(), {"quantum": MOLECULAR})


class SeedRegistryGuardsTests(unittest.TestCase):
    """Six guards in `seeds.py` that the suite did not enforce.

    Found by sweeping the module rather than by reading it: 6 of its 9
    guards survived having their condition replaced with `False`, two of
    them added in this same change. Writing a guard and writing the test
    that makes it real are separate acts, and the second is the one that
    gets skipped.
    """

    def refuses(self, phrase, callable_, *args, **kwargs):
        with self.assertRaises(ValueError) as caught:
            callable_(*args, **kwargs)
        self.assertIn(phrase, str(caught.exception))

    def test_a_charter_must_declare_the_shape_it_proposes(self):
        for shape in ("", "   ", None):
            with self.subTest(shape=shape):
                self.refuses(
                    "declares the shape of pathway",
                    SeedCharter,
                    team_id="chemistry_molecular",
                    claim_ids=(MOLECULAR,),
                    shape=shape,
                )

    def test_a_bare_string_is_not_a_list_of_claim_ids(self):
        """`tuple("CLM:...")` is one id per character, and each would fail
        parsing for an unrelated reason -- so the message is pinned."""
        self.refuses(
            "must be a sequence of identifiers",
            SeedCharter,
            team_id="chemistry_molecular",
            claim_ids=MOLECULAR,
            shape="molecular composition",
        )

    def test_a_seed_source_needs_a_typed_charter(self):
        self.refuses("built from a SeedCharter", TeamSeedSource, "chemistry_molecular")

    def test_the_registry_needs_typed_sources(self):
        self.refuses(
            "must be TeamSeedSource records",
            CouncilSeedRegistry,
            CouncilRouter(CouncilRegistry()),
            ["chemistry_molecular"],
        )

    def test_one_claim_has_one_owner(self):
        """Two teams chartering the same claim makes a finding unattributable."""
        both = CouncilSeedRegistry(
            CouncilRouter(CouncilRegistry()),
            [
                TeamSeedSource(
                    SeedCharter(
                        team_id="chemistry_molecular",
                        claim_ids=(MOLECULAR,),
                        shape="molecular composition",
                    )
                ),
                TeamSeedSource(
                    SeedCharter(
                        team_id="materials_condensed_matter",
                        claim_ids=(MOLECULAR,),
                        shape="condensed phase",
                    )
                ),
            ],
        )
        self.refuses("one claim has", both.owner_of, MOLECULAR)

    def test_a_single_owner_is_returned_not_refused(self):
        self.assertEqual(registry().owner_of(MOLECULAR), "chemistry_molecular")

    def test_an_unowned_claim_returns_none_rather_than_raising(self):
        """None is the answer; the refusal belongs to whoever wanted a charter."""
        self.assertIsNone(registry().owner_of(ORPHAN))

    def test_a_bare_string_is_not_a_level_mapping(self):
        self.refuses(
            "mapping of level -> claim id", level_charters_for, registry(), "molecular"
        )


class TheMutationToolRunsAsDocumentedTests(unittest.TestCase):
    """`scripts/mutate_guards.py --run` crashed with NameError when first
    committed: the dispatch ran before the function it called was defined.

    The table in `validation/mutation-table-resources.md` told a reader to
    run exactly that. This is the same defect class as the skills' own
    documented commands, found again twenty minutes later, so it is pinned
    the same way -- by running it.
    """

    def test_both_documented_forms_are_usable(self):
        import subprocess
        import sys
        import tempfile
        from pathlib import Path

        root = Path(__file__).resolve().parent.parent
        script = root / "scripts/mutate_guards.py"
        env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
        with tempfile.TemporaryDirectory() as tmp:
            generate = subprocess.run(
                [sys.executable, str(script), "src/brahma/core.py", tmp],
                cwd=root, capture_output=True, text=True, env=env, timeout=120,
            )
            self.assertEqual(generate.returncode, 0, generate.stderr[:400])
            self.assertIn("guards found", generate.stdout)
            self.assertTrue((Path(tmp) / "index.json").is_file())

            # --run is not executed here: it runs the whole suite per mutant,
            # which would recurse into this test. Its entry point is checked
            # instead, which is where the NameError lived.
            usage = subprocess.run(
                [sys.executable, str(script), "--run"],
                cwd=root, capture_output=True, text=True, env=env, timeout=60,
            )
            self.assertNotIn("NameError", usage.stderr)
            self.assertNotIn("Traceback", usage.stderr)
            self.assertIn("usage:", usage.stdout)

    def test_the_committed_table_names_commands_that_exist(self):
        from pathlib import Path
        import re

        table = (Path(__file__).resolve().parent.parent
                 / "validation/mutation-table-resources.md").read_text(encoding="utf-8")
        scripts = set(re.findall(r"python3 (scripts/[A-Za-z0-9_]+\.py)", table))
        self.assertTrue(scripts, "the table should document how to reproduce it")
        for name in scripts:
            with self.subTest(script=name):
                self.assertTrue(
                    (Path(__file__).resolve().parent.parent / name).is_file()
                )


if __name__ == "__main__":
    unittest.main()
