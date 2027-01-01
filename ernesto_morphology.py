"""ERNESTO — Controlled morphological variant matching.

This module uses curated surface forms.
It is not a general morphological analyzer.
"""

import re
import unicodedata


VARIANTS = {
    "tr": {
        "abonelik": (
            "aboneliği",
            "aboneliğiniz",
            "aboneliğinizin",
            "aboneliğimiz",
            "abonelikler",
            "abonelikleri",
            "abonelikten",
            "aboneliğe",
            "aboneliğin"
        ),
        "şifre": (
            "şifreniz",
            "şifrenizi",
            "şifrenizin",
            "şifreler",
            "şifreyi"
        ),
        "parola": (
            "parolanız",
            "parolanızı",
            "parolanızın",
            "parolalar",
            "parolayı"
        ),
        "deneme": (
            "denemeyi",
            "denemeniz",
            "denemenizin"
        ),
        "dava": (
            "davayı",
            "davanın",
            "davalar"
        )
    },
    "de": {
        "abonnement": ("abonnements",),
        "passwort": ("passwörter", "passworts"),
        "testphase": ("testphasen",)
    },
    "fr": {
        "abonnement": ("abonnements",),
        "essai": ("essais",)
    },
    "es": {
        "suscripción": ("suscripciones",),
        "contraseña": ("contraseñas",),
        "prueba": ("pruebas",)
    },
    "it": {
        "abbonamento": ("abbonamenti",),
        "prova": ("prove",)
    },
    "en": {
        "subscription": ("subscriptions",),
        "password": ("passwords",),
        "trial": ("trials",)
    }
}


def normalize(text, language=""):
    text = unicodedata.normalize("NFC", text)

    if language == "tr":
        text = text.replace("I", "ı").replace("İ", "i")

    return text.casefold()


def expand_term(term, language):
    base = normalize(term, language)

    variants = VARIANTS.get(
        language, {}
    ).get(base, ())

    return tuple(dict.fromkeys(
        (base,) + variants
    ))


def match_term(text, term, language):
    normalized = normalize(text, language)
    matches = []

    for variant in expand_term(term, language):
        pattern = (
            r"(?<!\w)"
            + re.escape(variant)
            + r"(?!\w)"
        )

        if re.search(pattern, normalized):
            matches.append(variant)

    return matches


def contains_variant(text, term, language):
    return bool(match_term(
        text, term, language
    ))
