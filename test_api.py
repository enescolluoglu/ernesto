"""ERNESTO — API contract tests."""

import unittest

from unittest.mock import Mock, patch

from fastapi.testclient import TestClient

from ernesto_api import app


class APIChecks(unittest.TestCase):

    def setUp(self):

        self.client = TestClient(app)

        self.segment = {
            "segment_id": "SEG-001",
            "source": "Your subscription has expired.",
            "target": "Aboneliğiniz sona erdi.",
            "language": "tr"
        }

        self.pipeline = Mock()
        self.pipeline.assess.return_value = []

        self.patcher = patch(
            "ernesto_api.get_pipeline",
            return_value=self.pipeline
        )

        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.addCleanup(self.client.close)

    def test_health(self):

        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    def test_capabilities(self):

        response = self.client.get("/v1/capabilities")

        self.assertEqual(response.status_code, 200)
        self.assertIn("tr", response.json()["target_languages"])

    def test_human_approval(self):

        data = self.client.get("/v1/capabilities").json()

        self.assertTrue(data["human_approval_required"])
        self.assertFalse(data["automatic_repair"])

    def test_valid_segment(self):

        response = self.client.post(
            "/v1/analyze",
            json=self.segment
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["issue_candidates"], 0)
        self.assertIsNone(response.json()["confirmed_errors"])

    def test_candidate(self):

        issue = Mock()

        issue.to_dict.return_value = {
            "detector": "semantic_rule"
        }

        self.pipeline.assess.return_value = [issue]

        response = self.client.post(
            "/v1/analyze",
            json=self.segment
        )

        self.assertTrue(response.json()["review_required"])
        self.assertEqual(response.json()["issue_candidates"], 1)

    def test_invalid_language(self):

        self.segment["language"] = "xx"

        response = self.client.post(
            "/v1/analyze",
            json=self.segment
        )

        self.assertEqual(response.status_code, 422)

    def test_empty_source(self):

        self.segment["source"] = ""

        response = self.client.post(
            "/v1/analyze",
            json=self.segment
        )

        self.assertEqual(response.status_code, 422)

    def test_blank_target(self):

        self.segment["target"] = "   "

        response = self.client.post(
            "/v1/analyze",
            json=self.segment
        )

        self.assertEqual(response.status_code, 422)

    def test_missing_field(self):

        del self.segment["source"]

        response = self.client.post(
            "/v1/analyze",
            json=self.segment
        )

        self.assertEqual(response.status_code, 422)

    def test_extra_field(self):

        self.segment["automatic_repair"] = True

        response = self.client.post(
            "/v1/analyze",
            json=self.segment
        )

        self.assertEqual(response.status_code, 422)

    def test_text_limit(self):

        self.segment["source"] = "a" * 5001

        response = self.client.post(
            "/v1/analyze",
            json=self.segment
        )

        self.assertEqual(response.status_code, 422)

    def test_batch(self):

        second = {
            **self.segment,
            "segment_id": "SEG-002"
        }

        response = self.client.post(
            "/v1/analyze/batch",
            json={"segments": [self.segment, second]}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["segments"], 2)

    def test_duplicate_ids(self):

        response = self.client.post(
            "/v1/analyze/batch",
            json={"segments": [self.segment, self.segment]}
        )

        self.assertEqual(response.status_code, 422)

    def test_empty_batch(self):

        response = self.client.post(
            "/v1/analyze/batch",
            json={"segments": []}
        )

        self.assertEqual(response.status_code, 422)

    def test_batch_limit(self):

        segments = [
            {**self.segment, "segment_id": str(i)}
            for i in range(101)
        ]

        response = self.client.post(
            "/v1/analyze/batch",
            json={"segments": segments}
        )

        self.assertEqual(response.status_code, 422)

    def test_openapi(self):

        response = self.client.get("/openapi.json")

        self.assertEqual(response.status_code, 200)
        self.assertIn("/v1/analyze", response.json()["paths"])


if __name__ == "__main__":
    unittest.main()
