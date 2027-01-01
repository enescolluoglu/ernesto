"""ERNESTO — Configurable terminology assessment."""

import json
import re
import unicodedata
from ernesto_morphology import contains_variant
from pathlib import Path
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class TerminologyIssue:
    term_id: str
    source_term: str
    signal: str
    evidence: str
    category: str = "Terminology"
    subcategory: str = "Unspecified"
    risk: str = "unassigned"
    review_required: bool = True

    def to_dict(self):
        return asdict(self)


def normalize(text):
    return unicodedata.normalize(
        "NFC", text
    ).casefold()


def contains_term(text, term):
    pattern = (
        r"(?<!\w)"
        + re.escape(normalize(term))
        + r"(?!\w)"
    )

    return bool(re.search(
        pattern, normalize(text)
    ))


def validate_termbase(data):
    if not isinstance(data, dict):
        raise ValueError("Invalid termbase")

    if data.get("source_language") != "en":
        raise ValueError("Expected English source language")

    terms = data.get("terms")

    if not isinstance(terms, list):
        raise ValueError("Expected a terms array")

    ids = set()

    for term in terms:
        if not isinstance(term, dict):
            raise ValueError("Invalid term record")

        for key in ("id", "source", "domain"):
            if not isinstance(term.get(key), str):
                raise ValueError(f"Invalid field: {key}")

            if not term[key].strip():
                raise ValueError(f"Empty field: {key}")

        if term["id"] in ids:
            raise ValueError("Duplicate term ID")

        ids.add(term["id"])

        translations = term.get("translations")

        if not isinstance(translations, dict):
            raise ValueError("Invalid translations")

        for language, entry in translations.items():
            if not isinstance(entry, dict):
                raise ValueError("Invalid language entry")

            for key in ("approved", "forbidden"):
                values = entry.get(key, [])

                if not isinstance(values, list):
                    raise ValueError("Invalid term list")

                if not all(
                    isinstance(v, str) and v.strip()
                    for v in values
                ):
                    raise ValueError("Invalid term value")

            approved = {
                normalize(v)
                for v in entry.get("approved", [])
            }

            forbidden = {
                normalize(v)
                for v in entry.get("forbidden", [])
            }

            if approved & forbidden:
                raise ValueError(
                    "Conflicting terminology entries"
                )

    return data


def load_termbase(path):
    data = json.loads(
        Path(path).read_text(encoding="utf-8")
    )

    return validate_termbase(data)


def assess_terminology(
    source,
    target,
    language,
    domain,
    termbase
):
    issues = []

    for term in termbase["terms"]:

        if term["domain"] not in (
            domain, "general"
        ):
            continue

        if not contains_variant(
            source, term["source"], "en"
        ):
            continue

        entry = term["translations"].get(language)

        if not entry:
            continue

        approved = entry.get("approved", [])
        forbidden = entry.get("forbidden", [])

        forbidden_hits = [
            value for value in forbidden
            if contains_variant(target, value, language)
        ]

        if forbidden_hits:
            issues.append(TerminologyIssue(
                term_id=term["id"],
                source_term=term["source"],
                signal="Forbidden terminology",
                evidence=(
                    "Forbidden terms detected: "
                    + ", ".join(forbidden_hits)
                )
            ))

        elif approved and not any(
            contains_variant(target, value, language)
            for value in approved
        ):
            issues.append(TerminologyIssue(
                term_id=term["id"],
                source_term=term["source"],
                signal="Approved term not found",
                evidence=(
                    "Expected one of: "
                    + ", ".join(approved)
                )
            ))

    return issues
