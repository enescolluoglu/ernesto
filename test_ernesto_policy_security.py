"""Credential and Unicode XML security regression tests."""

import secrets
import unittest

from unittest.mock import patch
from fastapi import FastAPI

from ernesto_secure import LocalGateway
import ernesto_xml_security as xml


class CredentialPolicyTests(unittest.TestCase):

    def setUp(self):
        self.app = FastAPI()

    def test_generated_key_accepted(self):
        key = secrets.token_hex(32)
        gateway = LocalGateway(self.app, key)
        self.assertEqual(gateway.key, key.encode("ascii"))

    def test_uppercase_hex_accepted(self):
        key = secrets.token_hex(32).upper()
        gateway = LocalGateway(self.app, key)
        self.assertEqual(gateway.key, key.encode("ascii"))

    def test_short_key_rejected(self):
        with self.assertRaises(ValueError):
            LocalGateway(self.app, "a" * 32)

    def test_long_key_rejected(self):
        with self.assertRaises(ValueError):
            LocalGateway(self.app, "a" * 65)

    def test_nonhex_key_rejected(self):
        with self.assertRaises(ValueError):
            LocalGateway(self.app, "z" * 64)

    def test_unicode_key_rejected(self):
        with self.assertRaises(ValueError):
            LocalGateway(self.app, "ş" * 64)

    def test_whitespace_key_rejected(self):
        with self.assertRaises(ValueError):
            LocalGateway(self.app, "a" * 63 + " ")

    def test_empty_key_rejected(self):
        with self.assertRaises(ValueError):
            LocalGateway(self.app, "")

    def test_nonstring_key_rejected(self):
        with self.assertRaises(ValueError):
            LocalGateway(self.app, None)


class UnicodeXMLPolicyTests(unittest.TestCase):

    def test_unicode_byte_boundary(self):
        data = "<r>şş</r>"

        with patch.object(
            xml, "MAX_BYTES",
            len(data.encode("utf-8"))
        ):
            root = xml.secure_fromstring(data)
            self.assertEqual(root.text, "şş")

    def test_unicode_byte_limit_exceeded(self):
        data = "<r>şş</r>"

        with patch.object(
            xml, "MAX_BYTES", len(data)
        ):
            with self.assertRaisesRegex(ValueError, "size"):
                xml.secure_fromstring(data)

    def test_bytes_boundary(self):
        data = "<r>şş</r>".encode("utf-8")

        with patch.object(
            xml, "MAX_BYTES", len(data)
        ):
            root = xml.secure_fromstring(data)
            self.assertEqual(root.text, "şş")

    def test_ascii_string_boundary(self):
        data = "<r>hello</r>"

        with patch.object(
            xml, "MAX_BYTES", len(data)
        ):
            root = xml.secure_fromstring(data)
            self.assertEqual(root.text, "hello")


if __name__ == "__main__":
    unittest.main()
