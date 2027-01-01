"""ERNESTO — Central configuration management."""

import json
from pathlib import Path

ENGINES = {
    "english_residue",
    "semantic",
    "structural",
    "terminology"
}

LANGUAGES = {"tr", "de", "fr", "es", "it"}

DOMAINS = {
    "software", "legal", "medical", "unknown"
}


def validate_config(config):

    if not isinstance(config, dict):
        raise ValueError("Configuration must be an object")

    if config.get("source_language") != "en":
        raise ValueError("Only English source is supported")

    if config.get("domain") not in DOMAINS:
        raise ValueError("Unsupported domain")

    engines = config.get("engines")

    if not isinstance(engines, dict):
        raise ValueError("Invalid engine configuration")

    if set(engines) != ENGINES:
        raise ValueError("Unexpected or missing engines")

    if any(type(v) is not bool for v in engines.values()):
        raise ValueError("Engine settings must be boolean")

    languages = config.get("supported_languages")

    if not isinstance(languages, list) or not languages:
        raise ValueError("Invalid language configuration")

    if not all(
        isinstance(v, str) and v in LANGUAGES
        for v in languages
    ):
        raise ValueError("Unsupported target language")

    terminology = config.get("terminology")

    if not isinstance(terminology, dict):
        raise ValueError("Invalid terminology settings")

    if not isinstance(terminology.get("path"), str):
        raise ValueError("Invalid termbase path")

    review = config.get("review")

    if not isinstance(review, dict):
        raise ValueError("Invalid review configuration")

    if review.get("human_approval_required") is not True:
        raise ValueError("Human approval is mandatory")

    if review.get("automatic_repair") is not False:
        raise ValueError("Automatic repair is disabled")

    return config


def load_config(path="config/pipeline.json"):

    data = json.loads(
        Path(path).read_text(encoding="utf-8")
    )

    return validate_config(data)
