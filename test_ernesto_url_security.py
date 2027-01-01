"""Security regression tests for research data downloads."""

import unittest
from unittest.mock import patch

import ernesto_external_mqm as mqm


class URLSecurityTests(unittest.TestCase):

    def test_approved_url(self):
        self.assertEqual(
            mqm.validate_download_url(mqm.URL),
            mqm.ALLOWED_URL,
        )

    def test_http_rejected(self):
        with self.assertRaises(ValueError):
            mqm.validate_download_url(
                mqm.URL.replace("https://", "http://")
            )

    def test_file_scheme_rejected(self):
        with self.assertRaises(ValueError):
            mqm.validate_download_url("file:///tmp/test")

    def test_ftp_rejected(self):
        with self.assertRaises(ValueError):
            mqm.validate_download_url(
                "ftp://example.invalid/test"
            )

    def test_unapproved_host(self):
        with self.assertRaises(ValueError):
            mqm.validate_download_url(
                "https://example.invalid/test"
            )

    def test_localhost_rejected(self):
        with self.assertRaises(ValueError):
            mqm.validate_download_url(
                "https://127.0.0.1/test"
            )

    def test_credentials_rejected(self):
        with self.assertRaises(ValueError):
            mqm.validate_download_url(
                mqm.URL.replace(
                    "https://", "https://user:pass@"
                )
            )

    def test_unapproved_port(self):
        with self.assertRaises(ValueError):
            mqm.validate_download_url(
                mqm.URL.replace(
                    "raw.githubusercontent.com",
                    "raw.githubusercontent.com:8443",
                )
            )

    def test_modified_path(self):
        with self.assertRaises(ValueError):
            mqm.validate_download_url(mqm.URL + ".other")

    def test_query_rejected(self):
        with self.assertRaises(ValueError):
            mqm.validate_download_url(mqm.URL + "?test=1")

    def test_redirect_rejected(self):
        handler = mqm.RejectRedirects()

        with self.assertRaisesRegex(ValueError, "redirect"):
            handler.redirect_request(
                None, None, 302, "Found", {},
                "https://example.invalid/test",
            )

    def test_secure_open_contract(self):
        with patch.object(mqm, "build_opener") as factory:
            opener = factory.return_value

            result = mqm.secure_open(mqm.URL)

            self.assertIs(result, opener.open.return_value)
            opener.open.assert_called_once_with(
                mqm.URL, timeout=35
            )
            self.assertIsInstance(
                factory.call_args.args[0],
                mqm.RejectRedirects,
            )


if __name__ == "__main__":
    unittest.main()
