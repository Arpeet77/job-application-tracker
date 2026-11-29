import os
import tempfile
import unittest

import app as tracker


class TrackerTests(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        tracker.app.config["DB_PATH"] = self.path
        tracker.init_db()
        self.client = tracker.app.test_client()

    def tearDown(self):
        os.remove(self.path)

    def add(self, **extra):
        body = {"company": "Acme", "role": "Intern"}
        body.update(extra)
        return self.client.post("/api/applications", json=body)

    def test_create_and_list(self):
        self.assertEqual(self.add().status_code, 201)
        rows = self.client.get("/api/applications").get_json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["status"], "Applied")

    def test_validation(self):
        res = self.client.post("/api/applications", json={"company": ""})
        self.assertEqual(res.status_code, 400)
        self.assertEqual(self.add(status="Nope").status_code, 400)

    def test_update_and_delete(self):
        app_id = self.add().get_json()["id"]
        res = self.client.put(f"/api/applications/{app_id}", json={"status": "Interview"})
        self.assertEqual(res.get_json()["status"], "Interview")
        self.assertEqual(self.client.delete(f"/api/applications/{app_id}").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/applications/{app_id}").status_code, 404)

    def test_stats_and_filter(self):
        self.add()
        self.add(status="Offer")
        stats = self.client.get("/api/stats").get_json()
        self.assertEqual(stats["total"], 2)
        self.assertEqual(stats["by_status"]["Offer"], 1)
        offers = self.client.get("/api/applications?status=Offer").get_json()
        self.assertEqual(len(offers), 1)


if __name__ == "__main__":
    unittest.main()
