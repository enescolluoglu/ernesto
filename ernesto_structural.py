"""ERNESTO — Structural integrity assessment.

Conservative, deterministic checks for
localization quality assurance.
Python 3.10+, standard library only.
"""

import re
from collections import Counter
from dataclasses import dataclass, asdict


PLACEHOLDER = re.compile(
    r"\{[^{}]+\}|"
    r"%\([A-Za-z_]\w*\)[sdif]|"
    r"%(?:\d+\$)?[sdif]"
)

TAG = re.compile(
    r"</?[A-Za-z][^<>]*>"
)

TAG_NAME = re.compile(
    r"<(/?)([A-Za-z][\w:.-]*)"
)

URL = re.compile(
    r"https?://[^\s<>\"']+"
)

EMAIL = re.compile(
    r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}"
)

NUMBER = re.compile(
    r"(?<!\w)\d+(?:[.,]\d+)*(?!\w)"
)

VOID_TAGS = {
    "area", "base", "br", "col",
    "embed", "hr", "img", "input",
    "link", "meta", "param",
    "source", "track", "wbr"
}

DEFAULT_PRODUCTS = (
    "OrbitDesk",
    "PayNest",
    "NovaPlan",
    "CloudBox"
)


@dataclass(frozen=True)
class StructuralIssue:
    signal: str
    category: str
    subcategory: str
    evidence: str
    risk: str = "unassigned"
    review_required: bool = True

    def to_dict(self):
        return asdict(self)


def compare_tokens(source, target, pattern):
    source_tokens = Counter(pattern.findall(source))
    target_tokens = Counter(pattern.findall(target))

    return (
        source_tokens - target_tokens,
        target_tokens - source_tokens
    )


def describe_difference(missing, added):
    return (
        f"Missing: {dict(missing)}; "
        f"Unexpected: {dict(added)}"
    )


def mask_protected(text):
    for pattern in (URL, EMAIL, TAG, PLACEHOLDER):
        text = pattern.sub(" ", text)

    return text


def check_tag_nesting(text):
    stack = []

    for tag in TAG.findall(text):
        match = TAG_NAME.match(tag)

        if not match:
            continue

        closing, name = match.groups()
        name = name.casefold()

        if closing:
            if name in VOID_TAGS:
                return False

            if not stack or stack[-1] != name:
                return False

            stack.pop()

        elif not tag.endswith("/>") and name not in VOID_TAGS:
            stack.append(name)

    return not stack


def product_counts(text, products):
    counts = Counter()

    for product in products:
        pattern = (
            r"(?<!\w)"
            + re.escape(product)
            + r"(?!\w)"
        )

        count = len(re.findall(pattern, text))

        if count:
            counts[product] = count

    return counts


def assess_structure(
    source,
    target,
    products=DEFAULT_PRODUCTS
):
    if not all(
        isinstance(value, str)
        for value in (source, target)
    ):
        raise ValueError("Expected text inputs")

    issues = []

    def add(signal, category, subcategory, evidence):
        issues.append(StructuralIssue(
            signal=signal,
            category=category,
            subcategory=subcategory,
            evidence=evidence
        ))

    checks = (
        (
            PLACEHOLDER,
            "Placeholder mismatch",
            "Design",
            "Markup"
        ),
        (
            TAG,
            "Tag mismatch",
            "Design",
            "Markup"
        ),
        (
            URL,
            "URL mismatch",
            "Accuracy",
            "Mistranslation"
        ),
        (
            EMAIL,
            "Email mismatch",
            "Accuracy",
            "Mistranslation"
        )
    )

    for pattern, signal, category, subcategory in checks:
        missing, added = compare_tokens(
            source, target, pattern
        )

        if missing or added:
            add(
                signal,
                category,
                subcategory,
                describe_difference(missing, added)
            )

    if check_tag_nesting(source) and not check_tag_nesting(target):
        add(
            "Invalid tag nesting",
            "Design",
            "Markup",
            "Target tags are incorrectly nested or unclosed."
        )

    missing, added = compare_tokens(
        mask_protected(source),
        mask_protected(target),
        NUMBER
    )

    if missing or added:
        add(
            "Numeric mismatch",
            "Accuracy",
            "Mistranslation",
            describe_difference(missing, added)
        )

    source_products = product_counts(source, products)
    target_products = product_counts(target, products)

    missing = source_products - target_products
    added = target_products - source_products

    if missing or added:
        add(
            "Product name mismatch",
            "Terminology",
            "Unspecified",
            describe_difference(missing, added)
        )

    return issues
