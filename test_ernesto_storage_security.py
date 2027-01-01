"""Regression tests for private atomic review storage."""

import stat
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ernesto_storage import (
    publish_review, prepare_root
)
from ernesto_persistence import load_session
from ernesto_issue_manager import enrich_report


class StorageSecurityTests(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.base = Path(self.temp.name)
        self.root = self.base / "reviews"

        self.report = enrich_report({
            "issues": [{
                "segment_id": "S",
                "category": "Design",
                "subcategory": "Markup",
                "detector": "structural_rule",
                "domain": "software",
                "original_signal": "Placeholder mismatch"
            }]
        })

    def mode(self, path):
        return stat.S_IMODE(path.stat().st_mode)

    def test_root_permissions(self):
        prepare_root(self.root)
        self.assertEqual(self.mode(self.root), 0o700)

    def test_existing_root_permissions(self):
        self.root.mkdir(mode=0o755)
        prepare_root(self.root)
        self.assertEqual(self.mode(self.root), 0o700)

    def test_default_parent_permissions(self):
        with patch(
            "ernesto_storage.Path.home",
            return_value=self.base
        ):
            root = self.base / ".ernesto" / "reviews"
            prepare_root(root)

            self.assertEqual(
                self.mode(root.parent), 0o700
            )
            self.assertEqual(
                self.mode(root), 0o700
            )

    def test_review_directory_permissions(self):
        rid, session = publish_review(
            self.root, self.report
        )

        self.assertEqual(
            self.mode(self.root / str(rid)), 0o700
        )

    def test_report_permissions(self):
        rid, session = publish_review(
            self.root, self.report
        )

        self.assertEqual(
            self.mode(
                self.root / str(rid) / "report.json"
            ),
            0o600
        )

    def test_session_permissions(self):
        rid, session = publish_review(
            self.root, self.report
        )

        self.assertEqual(
            self.mode(
                self.root / str(rid) / "session.json"
            ),
            0o600
        )

    def test_session_roundtrip(self):
        import json

        rid, session = publish_review(
            self.root, self.report
        )

        directory = self.root / str(rid)

        report = json.loads(
            (directory / "report.json").read_text()
        )

        restored = load_session(
            report, directory / "session.json"
        )

        self.assertEqual(
            restored.export(), session.export()
        )

    def test_failure_cleanup(self):
        with patch(
            "ernesto_storage.save_session",
            side_effect=OSError("Simulated failure")
        ):
            with self.assertRaises(OSError):
                publish_review(
                    self.root, self.report
                )

        self.assertEqual(
            list(self.root.iterdir()), []
        )

    def test_unique_review_directories(self):
        first, _ = publish_review(
            self.root, self.report
        )

        second, _ = publish_review(
            self.root, self.report
        )

        self.assertNotEqual(first, second)
        self.assertEqual(
            len(list(self.root.iterdir())), 2
        )

    def test_storage_symlink_rejected(self):
        destination = self.base / "destination"
        destination.mkdir()

        self.root.symlink_to(
            destination, target_is_directory=True
        )

        with self.assertRaises(ValueError):
            prepare_root(self.root)

        self.assertEqual(
            list(destination.iterdir()), []
        )


if __name__ == "__main__":
    unittest.main()
