"""Security regression tests for the shared XML parser."""

import unittest
from unittest.mock import patch
from xml.etree.ElementTree import ParseError

import ernesto_xml_security as security


class XMLSecurityTests(unittest.TestCase):

    def test_valid_xml(self):
        root = security.secure_fromstring(b"<root>hello</root>")
        self.assertEqual(root.tag, "root")
        self.assertEqual(root.text, "hello")

    def test_unicode_content(self):
        root = security.secure_fromstring(
            "<root>Türkçe Deutsch</root>".encode("utf-8")
        )
        self.assertEqual(root.text, "Türkçe Deutsch")

    def test_namespace_preservation(self):
        root = security.secure_fromstring(
            b'<root xmlns="urn:ernesto:test"/>'
        )
        self.assertEqual(root.tag, "{urn:ernesto:test}root")

    def test_predefined_entities(self):
        root = security.secure_fromstring(
            b"<root>A &amp; B</root>"
        )
        self.assertEqual(root.text, "A & B")

    def test_inline_content(self):
        root = security.secure_fromstring(
            b"<root>A<g>B</g>C</root>"
        )
        self.assertEqual(root.text, "A")
        self.assertEqual(root[0].text, "B")
        self.assertEqual(root[0].tail, "C")

    def test_dtd_rejected(self):
        with self.assertRaises(ValueError):
            security.secure_fromstring(
                b"<!DOCTYPE root><root/>"
            )

    def test_custom_entity_rejected(self):
        with self.assertRaises(ValueError):
            security.secure_fromstring(
                b'<!DOCTYPE root [<!ENTITY demo "test">]>'
                b'<root>&demo;</root>'
            )

    def test_external_reference_rejected(self):
        with self.assertRaises(ValueError):
            security.secure_fromstring(
                b'<!DOCTYPE root SYSTEM '
                b'"https://example.invalid/test.dtd"><root/>'
            )

    def test_depth_limit(self):
        with patch.object(security, "MAX_DEPTH", 4):
            with self.assertRaisesRegex(ValueError, "nesting"):
                security.secure_fromstring(
                    b"<a>" * 5 + b"</a>" * 5
                )

    def test_depth_boundary(self):
        with patch.object(security, "MAX_DEPTH", 4):
            root = security.secure_fromstring(
                b"<a>" * 4 + b"</a>" * 4
            )
            self.assertEqual(root.tag, "a")

    def test_element_limit(self):
        with patch.object(security, "MAX_ELEMENTS", 3):
            with self.assertRaisesRegex(ValueError, "element"):
                security.secure_fromstring(
                    b"<root><a/><b/><c/></root>"
                )

    def test_element_boundary(self):
        with patch.object(security, "MAX_ELEMENTS", 3):
            root = security.secure_fromstring(
                b"<root><a/><b/></root>"
            )
            self.assertEqual(len(root), 2)

    def test_size_limit(self):
        with patch.object(security, "MAX_BYTES", 16):
            with self.assertRaisesRegex(ValueError, "size"):
                security.secure_fromstring(
                    b"<root>" + b"x" * 20 + b"</root>"
                )

    def test_malformed_xml(self):
        with self.assertRaises(ParseError):
            security.secure_fromstring(b"<root>")


if __name__ == "__main__":
    unittest.main()
