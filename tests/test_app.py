"""
Unit tests for Women Safety Companion
Tests backend Pandas analytical calculations, database CRUD, and Flask endpoints.
"""

import unittest
import json
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app
from database import db, hash_password
import appbackend

class TestWomenSafetyCompanion(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_hash_password(self):
        # SHA-256 test matching Chapter 3 of report
        h1 = hash_password("admin123")
        self.assertEqual(len(h1), 64)
        self.assertEqual(h1, hash_password("admin123"))
        self.assertNotEqual(h1, hash_password("different"))

    def test_haversine(self):
        # BMSCE to Jayanagar 4th Block (~2.2 km)
        d = appbackend.haversine(12.9432, 77.5738, 12.9298, 77.5834)
        self.assertGreater(d, 1.0)
        self.assertLess(d, 5.0)

    def test_crime_hotspots(self):
        hotspots = appbackend.crime_hotspots(top_n=5)
        self.assertIsInstance(hotspots, list)
        self.assertGreater(len(hotspots), 0)
        self.assertIn("AREA", hotspots[0])
        self.assertIn("TOTAL_INCIDENTS", hotspots[0])

    def test_unsafe_time_analysis(self):
        res = appbackend.unsafe_time_analysis()
        self.assertIn("hourly", res)
        self.assertIn("windows", res)
        self.assertEqual(len(res["hourly"]), 24)

    def test_simple_risk_score(self):
        score_res = appbackend.simple_risk_score(12.9432, 77.5738)
        self.assertIn("score", score_res)
        self.assertIn("level", score_res)
        self.assertIn(score_res["level"], ["Low", "Moderate", "High"])

    def test_search_police_stations_by_area(self):
        results = appbackend.search_stations_by_area("Basavanagudi")
        self.assertGreater(len(results), 0)
        self.assertTrue(any("Basavanagudi" in r["AREA"] for r in results))

    def test_sos_trigger_backend(self):
        res = appbackend.sos_trigger(
            username="test_user",
            location_text="Test Landmark, Basavanagudi",
            lat=12.9432,
            lon=77.5738,
            custom_message="Testing SOS unit test"
        )
        self.assertTrue(res["success"])
        self.assertIn("sos_code", res)
        self.assertIn("alert_text", res)

    def test_web_routes(self):
        # Home
        r_home = self.client.get("/")
        self.assertEqual(r_home.status_code, 200)

        # Police
        r_police = self.client.get("/police")
        self.assertEqual(r_police.status_code, 200)

        # Crime Stats
        r_crime = self.client.get("/crime-stats")
        self.assertEqual(r_crime.status_code, 200)

        # Safety Guide
        r_guide = self.client.get("/guide")
        self.assertEqual(r_guide.status_code, 200)

        # Reports
        r_rep = self.client.get("/reports")
        self.assertEqual(r_rep.status_code, 200)

    def test_api_sos_endpoint(self):
        resp = self.client.post("/api/sos/trigger", json={
            "location_text": "Bull Temple Road, Basavanagudi",
            "latitude": 12.9432,
            "longitude": 77.5738,
            "message": "Immediate assistance requested"
        })
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertTrue(data["success"])

if __name__ == "__main__":
    unittest.main()
