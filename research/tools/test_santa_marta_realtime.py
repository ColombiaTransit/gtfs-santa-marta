import os
import unittest
from audit_santa_marta_realtime import compare


@unittest.skipUnless(os.environ.get("SM_CURRENT_ZIP") and os.environ.get("SM_PLANNED_ZIP"),
                     "set SM_CURRENT_ZIP and SM_PLANNED_ZIP to the pinned release ZIPs")
class ReleaseAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = compare(os.environ["SM_CURRENT_ZIP"], os.environ["SM_PLANNED_ZIP"])

    def test_release_identity(self):
        self.assertEqual(self.result["current"]["sha256"], "b4a39a3df50fae7a1261962f6890a06fd3a073c06d95231f9c26069d6783d07b")
        self.assertEqual(self.result["planned_research_only"]["sha256"], "4043fc685975867dbe8502ccb933a752ec594fa495101971e74f63d2e9a3466e")

    def test_route_inventory(self):
        self.assertEqual(self.result["current"]["route_types"], {"3": 24})
        self.assertEqual(self.result["planned_research_only"]["route_types"], {"3": 22})
        self.assertEqual(self.result["current"]["preoperational_route_candidates"], ["R03", "R11", "R16"])

    def test_network_separation(self):
        self.assertEqual(self.result["overlapping_route_ids"], [])
        self.assertEqual(self.result["current"]["declared_planned_routes"], 0)
        self.assertEqual(self.result["planned_research_only"]["declared_planned_routes"], 22)

    def test_trip_references(self):
        for k in ("current", "planned_research_only"):
            self.assertEqual(self.result[k]["unmatched_trip_route_ids"], [])
            self.assertEqual(self.result[k]["unmatched_frequency_trip_ids"], [])

    def test_frequency_service(self):
        self.assertEqual(self.result["current"]["frequency_exact_times"], {"0": 240})
        self.assertEqual(self.result["planned_research_only"]["frequency_exact_times"], {"0": 132})
