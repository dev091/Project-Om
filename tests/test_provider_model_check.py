"""A binary on PATH is not a provisioned model.

Found on the owner's Windows machine on 2026-09-28: `ollama` was installed and
`ollama list` showed **zero models**, yet `hermes-agent` reported AVAILABLE and
`resolve("hermes-agent")` returned it. The registry checked only that the
executable existed. That is DECLARED being reported as EXECUTABLE -- the exact
substitution `routing_contract.py` exists to forbid, one layer down.

A local model provider is provisioned only when (1) its backend binary is on
PATH, (2) an operator has *named* the model to use, and (3) that model's
manifest is actually present in the backend's local store. Nothing here runs
the model, starts a server or touches the network: presence of the manifest
is read from disk.

These tests are hermetic. They set PATH-lookup and the model store explicitly,
so the result does not depend on what happens to be installed on the machine
running them -- which is how the earlier tests came to fail on a machine that
had ollama and pass on one that did not.
"""

import os
import pathlib
import tempfile
import unittest
from unittest import mock

from src.runtime import providers
from src.runtime.providers import ProviderUnavailable, Status


def pull(store: pathlib.Path, name: str, tag: str = "latest",
         namespace: str = "library", host: str = "registry.ollama.ai") -> None:
    """Create the manifest file ollama writes when a model is pulled."""
    manifest = store / "manifests" / host / namespace / name / tag
    manifest.parent.mkdir(parents=True, exist_ok=True)
    manifest.write_text("{}", encoding="utf-8")


class _Env(unittest.TestCase):
    """Binary present, empty model store, no model named -- unless a test says otherwise."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.store = pathlib.Path(self._tmp.name) / "models"
        self.store.mkdir()
        env = {k: v for k, v in os.environ.items()
               if k not in ("OM_HERMES_MODEL", "OM_LOCAL_LLM_MODEL", "OLLAMA_MODELS")}
        env["OLLAMA_MODELS"] = str(self.store)
        self._env = mock.patch.dict(os.environ, env, clear=True)
        self._env.start()
        self._which = mock.patch.object(
            providers.shutil, "which",
            side_effect=lambda b: f"/usr/bin/{b}" if b == "ollama" else None)
        self._which.start()

    def tearDown(self):
        self._which.stop()
        self._env.stop()
        self._tmp.cleanup()


class BinaryAloneIsNotEnoughTests(_Env):
    def test_the_owner_machine_case_is_unprovisioned(self):
        """ollama on PATH, zero models, nothing named -> UNPROVISIONED."""
        self.assertIs(providers.HERMES_AGENT.status(), Status.UNPROVISIONED)

    def test_the_refusal_says_no_model_was_named(self):
        with self.assertRaises(ProviderUnavailable) as caught:
            providers.resolve("hermes-agent")
        message = str(caught.exception)
        self.assertIn("OM_HERMES_MODEL (no local model named)", message)
        self.assertNotIn("not on PATH", message)

    def test_naming_a_model_that_was_never_pulled_is_unprovisioned(self):
        os.environ["OM_HERMES_MODEL"] = "hermes4:36b"
        missing = providers.HERMES_AGENT.missing()
        self.assertEqual(len(missing), 1)
        self.assertIn("hermes4:36b", missing[0])
        self.assertIn("not pulled", missing[0])

    def test_a_different_pulled_model_does_not_count(self):
        """Some model being present is not the named model being present."""
        pull(self.store, "llama3.2")
        os.environ["OM_HERMES_MODEL"] = "hermes4:36b"
        self.assertIs(providers.HERMES_AGENT.status(), Status.UNPROVISIONED)


class ProvisionedOnlyWhenAllThreeHoldTests(_Env):
    def test_binary_named_and_pulled_is_available(self):
        pull(self.store, "hermes4", "36b")
        os.environ["OM_HERMES_MODEL"] = "hermes4:36b"
        self.assertIs(providers.HERMES_AGENT.status(), Status.AVAILABLE)
        self.assertIs(providers.resolve("hermes-agent"), providers.HERMES_AGENT)

    def test_surrounding_whitespace_in_the_name_is_not_part_of_it(self):
        pull(self.store, "hermes4", "36b")
        os.environ["OM_HERMES_MODEL"] = "  hermes4:36b \n"
        self.assertEqual(providers.HERMES_AGENT.missing(), [])

    def test_a_whitespace_only_name_names_no_model(self):
        os.environ["OM_HERMES_MODEL"] = "   "
        self.assertEqual(
            providers.HERMES_AGENT.missing(), ["OM_HERMES_MODEL (no local model named)"]
        )

    def test_an_untagged_name_means_latest(self):
        pull(self.store, "hermes4", "latest")
        os.environ["OM_HERMES_MODEL"] = "hermes4"
        self.assertEqual(providers.HERMES_AGENT.missing(), [])

    def test_a_namespaced_name_resolves_under_its_namespace(self):
        pull(self.store, "hermes", "q4", namespace="nousresearch")
        os.environ["OM_HERMES_MODEL"] = "nousresearch/hermes:q4"
        self.assertEqual(providers.HERMES_AGENT.missing(), [])

    def test_the_binary_is_still_required(self):
        pull(self.store, "hermes4", "36b")
        os.environ["OM_HERMES_MODEL"] = "hermes4:36b"
        with mock.patch.object(providers.shutil, "which", return_value=None):
            missing = providers.HERMES_AGENT.missing()
            with self.assertRaises(ProviderUnavailable) as caught:
                providers.resolve("hermes-agent")
        self.assertIn("ollama (not on PATH)", missing)
        self.assertIn("ollama (not on PATH)", str(caught.exception))

    def test_a_directory_at_the_manifest_path_is_not_a_manifest(self):
        (self.store / "manifests" / "registry.ollama.ai" / "library"
         / "hermes4" / "36b").mkdir(parents=True)
        os.environ["OM_HERMES_MODEL"] = "hermes4:36b"
        self.assertIs(providers.HERMES_AGENT.status(), Status.UNPROVISIONED)

    def test_a_name_that_escapes_the_store_is_refused(self):
        """A model name is data from the environment, not a path.

        Three segments, so only the per-segment rule can catch it; a
        four-segment escape would be caught by the depth rule instead and
        would prove nothing about this one.
        """
        for reference in ("../../passwd", "../library/x", "a/../b", "a\\b"):
            with self.subTest(reference=reference):
                os.environ["OM_HERMES_MODEL"] = reference
                missing = providers.HERMES_AGENT.missing()
                self.assertEqual(len(missing), 1)
                self.assertIn("invalid model reference", missing[0])

    def test_a_reference_deeper_than_host_namespace_name_is_refused(self):
        os.environ["OM_HERMES_MODEL"] = "a/b/c/d:t"
        missing = providers.HERMES_AGENT.missing()
        self.assertEqual(len(missing), 1)
        self.assertIn("invalid model reference", missing[0])

    def test_the_generic_local_runtime_follows_the_same_rule(self):
        self.assertIs(providers.LOCAL_LLM_RUNTIME.status(), Status.UNPROVISIONED)
        pull(self.store, "qwen3", "8b")
        os.environ["OM_LOCAL_LLM_MODEL"] = "qwen3:8b"
        self.assertIs(providers.LOCAL_LLM_RUNTIME.status(), Status.AVAILABLE)


class NothingIsRunTests(_Env):
    def test_checking_starts_no_process(self):
        os.environ["OM_HERMES_MODEL"] = "hermes4:36b"
        with mock.patch("subprocess.run") as run, mock.patch("subprocess.Popen") as popen:
            providers.HERMES_AGENT.missing()
        run.assert_not_called()
        popen.assert_not_called()

    def test_the_deterministic_default_is_untouched(self):
        self.assertEqual(providers.DETERMINISTIC_LOCAL.missing(), [])


if __name__ == "__main__":
    unittest.main()
