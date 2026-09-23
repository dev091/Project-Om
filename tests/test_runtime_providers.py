import json
import os
import unittest
from unittest.mock import patch

from src.runtime import providers, smoke


class ProviderRegistryTests(unittest.TestCase):
    def test_default_provider_is_local_and_available(self):
        provider = providers.resolve()
        self.assertIs(provider.locality, providers.Locality.LOCAL)
        self.assertIs(provider.status(), providers.Status.AVAILABLE)

    def test_unprovisioned_external_provider_raises_and_names_what_is_missing(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(providers.ProviderUnavailable) as caught:
                providers.resolve("jev-structured-decision")
        message = str(caught.exception)
        self.assertIn("OM_JEV_API_KEY", message)
        self.assertIn("unprovisioned", message)

    def test_resolve_never_substitutes_a_different_provider(self):
        """A caller must never silently receive a backend it did not request."""
        with patch.dict(os.environ, {}, clear=True):
            for name in providers.registry():
                try:
                    resolved = providers.resolve(name)
                except providers.ProviderUnavailable:
                    continue
                self.assertEqual(resolved.name, name)

    def test_unknown_provider_is_an_error_not_a_fallback(self):
        with self.assertRaises(providers.ProviderUnavailable) as caught:
            providers.resolve("does-not-exist")
        self.assertIn("unknown provider", str(caught.exception))

    def test_external_provider_becomes_available_only_when_provisioned(self):
        with patch.dict(
            os.environ,
            {"OM_JEV_API_KEY": "placeholder", "OM_JEV_BASE_URL": "http://localhost"},
            clear=False,
        ):
            self.assertIs(
                providers.JEV_STRUCTURED_DECISION.status(), providers.Status.AVAILABLE
            )
        with patch.dict(os.environ, {}, clear=True):
            self.assertIs(
                providers.JEV_STRUCTURED_DECISION.status(), providers.Status.UNPROVISIONED
            )

    def test_environment_report_declares_every_provider_with_a_locality(self):
        report = providers.environment_report()
        self.assertEqual(len(report["providers"]), len(providers.registry()))
        for entry in report["providers"]:
            self.assertIn(entry["locality"], {"local", "external"})
            self.assertIn(entry["status"], {"available", "unprovisioned"})
        self.assertEqual(report["default_provider"], providers.DEFAULT_PROVIDER)

    def test_provider_never_reads_credential_values(self):
        """Only presence is checked; a value must not appear in any output."""
        secret = "super-secret-value-do-not-log"
        with patch.dict(
            os.environ,
            {"OM_JEV_API_KEY": secret, "OM_JEV_BASE_URL": secret},
            clear=False,
        ):
            rendered = json.dumps(providers.environment_report())
        self.assertNotIn(secret, rendered)


class SmokeTests(unittest.TestCase):
    def test_smoke_passes_offline(self):
        report = smoke.run()
        failed = [row for row in report["checks"] if not row["passed"]]
        self.assertEqual(failed, [], f"smoke checks failed: {failed}")
        self.assertTrue(report["passed"])

    def test_smoke_reports_every_declared_check(self):
        report = smoke.run()
        self.assertEqual(
            [row["check"] for row in report["checks"]],
            [name for name, _ in smoke.CHECKS],
        )
        self.assertEqual(report["counts"]["total"], len(smoke.CHECKS))

    def test_smoke_receipt_is_json_serializable(self):
        json.dumps(smoke.run(), sort_keys=True)

    def test_a_failing_check_fails_the_run_and_is_not_swallowed(self):
        def explode() -> dict:
            raise RuntimeError("induced failure")

        with patch.object(smoke, "CHECKS", (("induced", explode),)):
            report = smoke.run()
        self.assertFalse(report["passed"])
        self.assertIn("induced failure", report["checks"][0]["error"])

    def test_benchmark_check_detects_drift_in_the_recording(self):
        from src.simulation.water_reference import evaluate, load_manifest

        drifted = evaluate(load_manifest())
        drifted["outputs"]["water_mass_g"] = "99.9999"
        # The check imports evaluate at call time, so the source module is the
        # correct patch target.
        with patch("src.simulation.water_reference.evaluate", return_value=drifted):
            with self.assertRaises(smoke.CheckFailed):
                smoke.check_water_benchmark_reproduces()


if __name__ == "__main__":
    unittest.main()
