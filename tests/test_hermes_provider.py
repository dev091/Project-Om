"""Hermes and Jev declared honestly, and kept out of the deterministic path.

Two models were asked for. They are not the same kind of thing and the
registry must not flatten them:

  Hermes Agent  MIT, open source, runs locally via ollama/vLLM/llama.cpp
  Jev           paid early-access API, needs credentials

The project's standing constraint is local-first with no paid services and no
credential changes, so Jev stays UNPROVISIONED by policy rather than by
accident, and Hermes stays UNPROVISIONED here by fact — this container has no
ollama, no GPU and 15 GB of RAM.

The rule that matters most: **neither may enter the autonomous cycle.** That
cycle's whole claim is that it runs with no model in the path. A model's only
job is proposing evidence, which then goes through the same gates as anything
else.
"""

import unittest

from src.runtime.providers import (
    DEFAULT_PROVIDER,
    Locality,
    ProviderUnavailable,
    registry,
    resolve,
)


def declared(name):
    """Inspect a declared provider without asserting it is usable.

    `resolve()` deliberately refuses an unprovisioned provider rather than
    returning it, so inspection goes through the registry. Using `resolve`
    here would have tested provisioning, not declaration.
    """
    return registry()[name]


class BothAreDeclaredTests(unittest.TestCase):
    def test_hermes_is_registered(self):
        self.assertIn("hermes-agent", registry())

    def test_jev_is_registered(self):
        self.assertIn("jev-structured-decision", registry())

    def test_the_default_is_still_deterministic_and_local(self):
        self.assertEqual(DEFAULT_PROVIDER, "deterministic-local")
        self.assertIs(resolve(DEFAULT_PROVIDER).locality, Locality.LOCAL)

    def test_declaring_a_provider_does_not_make_it_usable(self):
        """The important behaviour: neither resolves here, and neither
        silently falls back to the default."""
        for name in ("hermes-agent", "jev-structured-decision"):
            with self.subTest(provider=name):
                with self.assertRaises(ProviderUnavailable) as caught:
                    resolve(name)
                message = str(caught.exception)
                self.assertIn("unprovisioned", message)
                self.assertIn("no fallback is applied", message)

    def test_the_refusal_names_what_is_missing(self):
        # Asserting the literal "ollama" held only where the binary was
        # absent: on a machine with ollama installed and no model pulled, the
        # refusal correctly names the missing model instead. The rule is that
        # the refusal names *whatever* is missing, so assert exactly that;
        # the binary case is pinned hermetically in test_provider_model_check.
        missing = registry()["hermes-agent"].missing()
        self.assertTrue(missing, "hermes-agent must be unprovisioned here")
        with self.assertRaises(ProviderUnavailable) as caught:
            resolve("hermes-agent")
        for item in missing:
            self.assertIn(item, str(caught.exception))
        with self.assertRaises(ProviderUnavailable) as caught:
            resolve("jev-structured-decision")
        self.assertIn("OM_JEV_API_KEY", str(caught.exception))


class LocalityIsNotFlattenedTests(unittest.TestCase):
    """The difference between them is the whole point of the entry."""

    def test_hermes_is_local(self):
        self.assertIs(declared("hermes-agent").locality, Locality.LOCAL)

    def test_jev_is_external(self):
        self.assertIs(declared("jev-structured-decision").locality, Locality.EXTERNAL)

    def test_hermes_needs_a_binary_not_a_credential(self):
        hermes = declared("hermes-agent")
        self.assertTrue(hermes.required_binaries)
        self.assertEqual(hermes.required_env, ())

    def test_jev_needs_credentials(self):
        self.assertTrue(declared("jev-structured-decision").required_env)

    def test_no_local_provider_requires_a_credential(self):
        for name, provider in registry().items():
            if provider.locality is Locality.LOCAL:
                with self.subTest(provider=name):
                    self.assertEqual(provider.required_env, ())


class HonestAboutWhatIsRunningTests(unittest.TestCase):
    """Declaring a provider is not provisioning it."""

    def test_hermes_records_that_it_runs_without_api_cost(self):
        """Distinctive phrases, not substrings.

        `"mit" in notes` passed for the wrong reason: it matches "per*mit*ted"
        in another note, so a mutation deleting the licence line survived.
        """
        notes = " ".join(declared("hermes-agent").notes)
        self.assertIn("MIT licensed", notes)
        self.assertIn("zero API cost", notes)
        self.assertIn("localhost:11434/v1", notes)

    def test_jev_records_that_it_is_paid_and_unverified(self):
        notes = " ".join(declared("jev-structured-decision").notes).lower()
        self.assertIn("paid", notes)
        self.assertIn("unverified", notes)

    def test_neither_is_the_default(self):
        for name in ("hermes-agent", "jev-structured-decision"):
            with self.subTest(provider=name):
                self.assertNotEqual(DEFAULT_PROVIDER, name)


class ModelsStayOutOfTheAutonomousCycleTests(unittest.TestCase):
    """The daily runner claims no model in the path. Keep that true."""

    def test_the_runner_imports_no_provider_module(self):
        from pathlib import Path

        source = Path("src/trimurti/autonomy.py").read_text(encoding="utf-8")
        for forbidden in ("providers", "hermes", "jev", "ollama"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source.lower())

    def test_the_cycle_imports_no_provider_module(self):
        from pathlib import Path

        source = Path("src/trimurti/cycle.py").read_text(encoding="utf-8")
        for forbidden in ("providers", "hermes", "jev"):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source.lower())

    def test_every_provider_states_its_permitted_role(self):
        """A provider with no stated role is one nobody can audit."""
        for name, provider in registry().items():
            with self.subTest(provider=name):
                self.assertTrue(provider.notes, f"{name} states no role")


if __name__ == "__main__":
    unittest.main()
