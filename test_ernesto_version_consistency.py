"""Regression tests for API version consistency."""

import unittest
from unittest.mock import patch

from ernesto_api import app, health


class VersionConsistencyTests(unittest.TestCase):

    def test_health_matches_application_version(self):
        self.assertEqual(
            health()["version"],
            app.version
        )

    def test_health_reflects_updated_version(self):
        with patch.object(app, "version", "0.9.7-dev"):
            self.assertEqual(
                health()["version"],
                "0.9.7-dev"
            )

    def test_health_reflects_future_version(self):
        with patch.object(app, "version", "1.0.0"):
            self.assertEqual(
                health()["version"],
                "1.0.0"
            )


if __name__ == "__main__":
    unittest.main()
