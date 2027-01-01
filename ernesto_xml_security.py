"""Shared defensive XML parser for ERNESTO."""

from xml.etree import ElementTree as ET
from defusedxml.ElementTree import DefusedXMLParser
from defusedxml.common import DefusedXmlException

MAX_BYTES = 8 * 1024 * 1024
MAX_DEPTH = 128
MAX_ELEMENTS = 200000


class LimitedBuilder(ET.TreeBuilder):
    def __init__(self):
        super().__init__()
        self.depth = 0
        self.elements = 0

    def start(self, tag, attrs):
        self.depth += 1
        self.elements += 1

        if self.depth > MAX_DEPTH:
            raise ValueError("XML nesting limit exceeded")

        if self.elements > MAX_ELEMENTS:
            raise ValueError("XML element limit exceeded")

        return super().start(tag, attrs)

    def end(self, tag):
        result = super().end(tag)
        self.depth -= 1
        return result


def secure_fromstring(data):
    if (
        len(data.encode("utf-8"))
        if isinstance(data, str)
        else len(data)
    ) > MAX_BYTES:
        raise ValueError("XML size limit exceeded")

    parser = DefusedXMLParser(
        target=LimitedBuilder(),
        forbid_dtd=True,
        forbid_entities=True,
        forbid_external=True,
    )

    try:
        parser.feed(data)
        return parser.close()
    except DefusedXmlException as exc:
        raise ValueError("Unsafe XML: DTD, entity or external reference") from exc
