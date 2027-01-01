"""ERNESTO — Experimental neural semantic assessment."""

import math
from dataclasses import dataclass

MODEL_NAME = (
    "sentence-transformers/"
    "paraphrase-multilingual-MiniLM-L12-v2"
)


MODEL_REVISION = "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"


@dataclass(frozen=True)
class SemanticResult:
    similarity: float
    threshold: float
    review_required: bool
    model: str


def cosine_similarity(a, b):

    if len(a) != len(b) or len(a) == 0:
        raise ValueError("Invalid vector dimensions")

    if not all(math.isfinite(float(x)) for x in a):
        raise ValueError("Invalid source vector")

    if not all(math.isfinite(float(x)) for x in b):
        raise ValueError("Invalid target vector")

    dot = sum(float(x) * float(y) for x, y in zip(a, b))

    norm_a = math.sqrt(sum(float(x) ** 2 for x in a))
    norm_b = math.sqrt(sum(float(y) ** 2 for y in b))

    if not norm_a or not norm_b:
        raise ValueError("Zero-length vector")

    return max(-1.0, min(1.0, dot / (norm_a * norm_b)))


class NeuralSemanticEngine:

    def __init__(
        self,
        model_name=MODEL_NAME,
        threshold=0.65,
        encoder=None
    ):

        if not math.isfinite(threshold) or not -1 <= threshold <= 1:
            raise ValueError("Invalid similarity threshold")

        self.model_name = model_name
        self.threshold = threshold

        if encoder is None:
            from sentence_transformers import SentenceTransformer

            options = {
                "device": "cpu",
                "trust_remote_code": False,
            }

            if model_name == MODEL_NAME:
                options["revision"] = MODEL_REVISION

            encoder = SentenceTransformer(
                model_name,
                **options
            )

        self.encoder = encoder

    def assess(self, source, target):

        if not all(
            isinstance(text, str) and text.strip()
            for text in (source, target)
        ):
            raise ValueError("Invalid segment")

        vectors = self.encoder.encode(
            [source, target],
            normalize_embeddings=True,
            show_progress_bar=False
        )

        score = cosine_similarity(vectors[0], vectors[1])

        return SemanticResult(
            similarity=score,
            threshold=self.threshold,
            review_required=score < self.threshold,
            model=self.model_name
        )
