"""ERNESTO — Experimental multilingual polarity detection."""

import re
import unicodedata
from dataclasses import dataclass


PATTERNS = {
    "en": (
        r"\bcannot\b",
        r"\bnot\b",
        r"\bnever\b",
        r"\bno\b",
        r"\bwithout\b",
        r"\b\w+n't\b",
    ),
    "tr": (

        # Experimental controlled negative ability forms
        r"\b(?:aktar|yap|aç|kapat|başlat|kullan)(?:amam|amayız|amaz(?:sın(?:ız)?|lar|dır)?)\b",
        r"\b(?:sil|seç|indir|gönder|kayded|yükley|değiştir)(?:emem|emeyiz|emez(?:sin(?:iz)?|ler|dir)?)\b",
        # Turkish negative future tense
        # Includes person and copular suffixes.
        r"\b[^\W\d_]+(?:mayacağ(?:ım|ız)|meyeceğ(?:im|iz)|mayacak(?:sın(?:ız)?|lar|tır)?|meyecek(?:sin(?:iz)?|ler|tir)?)\b",
        r"\bdeğil\w*\b",
        r"\basla\b",
        r"\byok\b",
        r"\bhiçbir\b",
        r"\b\w+(?:mayın|meyin|mayınız|meyiniz)\b",
        r"\b\w+(?:madı|medi|mıyor|miyor|muyor|müyor)\w*\b",
    ),
    "de": (
        r"\bnicht\b",
        r"\bnie\b",
        r"\bkein(?:e|en|em|er|es)?\b",
        r"\bohne\b",
    ),
    "fr": (
        r"\bne\b",
        r"\bn['’]",
        r"\bpas\b",
        r"\bjamais\b",
        r"\bsans\b",
        r"\baucun(?:e)?\b",
    ),
    "es": (
        r"\bno\b",
        r"\bnunca\b",
        r"\bjamás\b",
        r"\bsin\b",
        r"\bningun[oa]?\b",
        r"\bningún\b",
    ),
    "it": (
        r"\bnon\b",
        r"\bmai\b",
        r"\bsenza\b",
        r"\bnessun[oa]?\b",
    ),
}


@dataclass(frozen=True)
class PolarityIssue:
    signal: str
    evidence: str
    category: str = "Accuracy"
    subcategory: str = "Mistranslation"
    risk: str = "unassigned"
    review_required: bool = True


def normalize(text, language):

    text = unicodedata.normalize("NFC", text)

    if language == "tr":
        text = text.replace("I", "ı").replace("İ", "i")

    return text.casefold().replace("’", "'")


def find_markers(text, language):

    if language not in PATTERNS:
        raise ValueError("Unsupported language")

    text = normalize(text, language)

    matches = []

    for pattern in PATTERNS[language]:
        matches.extend(re.findall(pattern, text))

    return sorted(set(matches))


def assess_polarity(source, target, language):

    source_markers = find_markers(source, "en")
    target_markers = find_markers(target, language)

    if bool(source_markers) == bool(target_markers):
        return []

    return [
        PolarityIssue(
            signal="Potential polarity mismatch",
            evidence=(
                f"Source negation markers: {source_markers}; "
                f"target negation markers: {target_markers}. "
                "Lexical heuristic; semantic review required."
            )
        )
    ]
