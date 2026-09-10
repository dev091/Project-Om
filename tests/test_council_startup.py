import unittest

from fastapi.testclient import TestClient
from src.council.api import app


class CouncilStartupTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health_loads_real_registry_without_claiming_workers(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        status = response.json()
        self.assertEqual(status['team_count'], 13)
        self.assertEqual(status['logical_agent_count'], 104)
        self.assertEqual(status['registered_skill_count'], 13)
        self.assertTrue(status['master_skill_loaded'])
        self.assertFalse(status['model_backend_configured'])
        self.assertEqual(status['independent_workers_started_by_api'], 0)
        self.assertFalse(status['research_execution_verified_by_health'])

    def test_plan_routes_water_to_chemistry_and_thermodynamics(self):
        response = self.client.post('/council/plan', json={'question': 'water benchmark'})
        self.assertEqual(response.status_code, 200)
        plan = response.json()
        self.assertIn('chemistry_molecular', plan['selected_teams'])
        self.assertIn('thermo_energy_statistical', plan['selected_teams'])
        self.assertIn('metrology_verification', plan['selected_teams'])
        self.assertIn('mahesh_safety_gate', plan['workflow'])

    def test_invalid_request_is_rejected(self):
        self.assertEqual(self.client.post('/council/plan', json={'question': ''}).status_code, 422)


if __name__ == '__main__':
    unittest.main()
