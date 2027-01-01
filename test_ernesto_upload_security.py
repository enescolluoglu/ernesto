"""File upload security regression tests."""

import io
import secrets
import unittest

from pathlib import Path
from threading import Lock
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.testclient import TestClient

from ernesto_api_files import (
    make_router, load_upload, UPLOAD_LIMIT
)
from ernesto_secure import gateway


ROOT = Path(__file__).resolve().parent

CFG = {
    "supported_languages": ["tr", "de", "fr", "es", "it"],
    "domain": "software"
}

CSV = (
    b"segment_id,source,target,language\n"
    b"1,Save,Kaydet,tr\n"
)


class UploadSecurityTests(unittest.TestCase):

    def setUp(self):
        self.key = secrets.token_hex(32)
        self.auth = {"X-API-Key": self.key}

        self.pipeline = Mock()
        self.pipeline.assess.return_value = []

        self.provider = Mock(return_value=self.pipeline)

        app = FastAPI()
        app.include_router(
            make_router(self.provider, Lock(), CFG)
        )

        self.client = TestClient(gateway(app, self.key))
        self.addCleanup(self.client.close)

    def send(self, blob=CSV, kind="csv",
             filename="input.csv", extra=None, **fields):

        files = {"file": (filename, blob)}
        files.update(extra or {})

        return self.client.post(
            "/v1/files/analyze",
            headers=self.auth,
            data={"format": kind, **fields},
            files=files
        )

    def reject(self, response, status):
        self.assertEqual(response.status_code, status)
        self.provider.assert_not_called()
        self.pipeline.assess.assert_not_called()

    def test_exact_upload_boundary(self):
        file = UploadFile(
            file=io.BytesIO(b"x" * UPLOAD_LIMIT)
        )
        self.addCleanup(file.file.close)
        self.assertEqual(
            len(load_upload(file)), UPLOAD_LIMIT
        )

    def test_upload_boundary_exceeded(self):
        file = UploadFile(
            file=io.BytesIO(b"x" * (UPLOAD_LIMIT + 1))
        )
        self.addCleanup(file.file.close)

        with self.assertRaises(HTTPException) as ctx:
            load_upload(file)

        self.assertEqual(ctx.exception.status_code, 413)

    def test_combined_upload_limit(self):
        size = 1600 * 1024

        response = self.send(
            blob=b"x" * size,
            extra={"glossary": ("terms.tbx", b"x" * size)}
        )

        self.reject(response, 413)

    def test_unsupported_format(self):
        self.reject(self.send(kind="exe"), 422)

    def test_empty_file(self):
        self.reject(self.send(blob=b""), 422)

    def test_invalid_encoding(self):
        self.reject(self.send(blob=b"\xff\xfe\xff"), 422)

    def test_unsupported_target_language(self):
        response = self.send(
            blob=b'{"save":"text"}',
            kind="json",
            language="ja",
            extra={
                "source_file": ("en.json", b'{"save":"Save"}')
            }
        )
        self.reject(response, 422)

    def test_unexpected_source_file(self):
        response = self.send(
            extra={
                "source_file": ("source.json", b"{}")
            }
        )
        self.reject(response, 422)

    def test_duplicate_json_keys(self):
        response = self.send(
            blob=b'{"save":"a","save":"b"}',
            kind="json",
            language="tr",
            extra={
                "source_file": ("en.json", b'{"save":"Save"}')
            }
        )
        self.reject(response, 422)

    def test_xliff12_dtd_rejected(self):
        response = self.send(
            blob=b'<!DOCTYPE xliff><xliff/>',
            kind="xliff12"
        )
        self.reject(response, 422)

    def test_xliff20_dtd_rejected(self):
        response = self.send(
            blob=b'<!DOCTYPE xliff><xliff/>',
            kind="xliff20"
        )
        self.reject(response, 422)

    def test_tmx_dtd_rejected(self):
        response = self.send(
            blob=b'<!DOCTYPE tmx><tmx/>',
            kind="tmx"
        )
        self.reject(response, 422)

    def test_tbx_dtd_rejected(self):
        response = self.send(
            extra={
                "glossary": (
                    "terms.tbx",
                    b'<!DOCTYPE tbx><tbx/>'
                )
            }
        )
        self.reject(response, 422)

    def test_record_limit_boundary(self):
        blob = b"segment_id,source,target,language\n"

        blob += b"".join(
            f"{i},Save,Kaydet,tr\n".encode()
            for i in range(100)
        )

        response = self.send(blob=blob)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["records"], 100)

    def test_record_limit_exceeded(self):
        blob = b"segment_id,source,target,language\n"

        blob += b"".join(
            f"{i},Save,Kaydet,tr\n".encode()
            for i in range(101)
        )

        self.reject(self.send(blob=blob), 422)

    def test_filename_path_isolation(self):
        with TemporaryDirectory() as tmp:
            destination = Path(tmp) / "unexpected.csv"

            response = self.send(
                filename=str(destination)
            )

            self.assertEqual(response.status_code, 200)
            self.assertFalse(destination.exists())

    def test_invalid_file_creates_no_review(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)

            with patch("ernesto_api_review.ROOT", root):
                response = self.send(
                    blob=b"<invalid",
                    kind="xliff12",
                    create_review="true"
                )

            self.reject(response, 422)
            self.assertEqual(list(root.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
