"""ERNESTO — Repair API contract tests."""

import unittest

from unittest.mock import patch

from fastapi.testclient import TestClient
from pydantic import ValidationError

from ernesto_api import app
from ernesto_api_repair import RepairResponse


class RepairAPITests(unittest.TestCase):

    def setUp(self):

        self.client = TestClient(app)
        self.addCleanup(self.client.close)

        self.segment = {
            "segment_id": "REP-001",
            "source": "Your subscription will be renewed.",
            "target": "Aboneliğiniz yeniden başlatılacaktır.",
            "language": "tr"
        }

        self.result = {
            "segment_id": "REP-001",
            "source": self.segment["source"],
            "original_target": self.segment["target"],
            "final_translation": self.segment["target"],
            "language": "tr",
            "proposal": "Aboneliğiniz yenilenecektir.",
            "status": "proposed",
            "validation": ["Human approval required."],
            "review_required": True,
            "similarity_before": 0.61,
            "similarity_after": 0.89
        }

    def test_endpoint_exists(self):

        data = self.client.get("/openapi.json").json()

        self.assertIn("/v1/repair", data["paths"])

    def test_valid_proposal(self):

        response = RepairResponse(**self.result)

        self.assertEqual(response.status, "proposed")

    def test_preserve_original(self):

        response = RepairResponse(**self.result)

        self.assertEqual(
            response.final_translation,
            self.segment["target"]
        )

    def test_automatic_replacement_blocked(self):

        self.result["final_translation"] = "Modified"

        with self.assertRaises(ValidationError):
            RepairResponse(**self.result)

    def test_human_review_required(self):

        self.result["review_required"] = False

        with self.assertRaises(ValidationError):
            RepairResponse(**self.result)

    def test_missing_proposal(self):

        self.result["proposal"] = None

        with self.assertRaises(ValidationError):
            RepairResponse(**self.result)

    def test_unchanged_proposal(self):

        self.result["proposal"] = self.segment["target"]

        with self.assertRaises(ValidationError):
            RepairResponse(**self.result)

    def test_no_supported_proposal(self):

        self.result["proposal"] = None
        self.result["status"] = "no_supported_proposal"

        response = RepairResponse(**self.result)

        self.assertIsNone(response.proposal)

    def test_rejected_proposal(self):

        self.result["status"] = "rejected"

        response = RepairResponse(**self.result)

        self.assertEqual(response.status, "rejected")

    def test_invalid_language(self):

        self.segment["language"] = "xx"

        response = self.client.post(
            "/v1/repair",
            json=self.segment
        )

        self.assertEqual(response.status_code, 422)

    def test_api_response(self):

        with patch("ernesto_api.get_pipeline"), patch(
            "ernesto_api_repair.HybridRepairEngine"
        ) as engine:

            engine.return_value.assess.return_value = self.result

            response = self.client.post(
                "/v1/repair",
                json=self.segment
            )

            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.json()["review_required"])

    def test_unknown_status(self):

        self.result["status"] = "automatically_applied"

        with self.assertRaises(ValidationError):
            RepairResponse(**self.result)


if __name__ == "__main__":
    unittest.main()
