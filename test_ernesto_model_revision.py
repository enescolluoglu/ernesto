import unittest
from unittest.mock import patch, Mock

from ernesto_neural import (
    MODEL_NAME,
    MODEL_REVISION,
    NeuralSemanticEngine,
)


class ModelRevisionTests(unittest.TestCase):

    @patch("sentence_transformers.SentenceTransformer")
    def test_default_revision_pinned(self, loader):
        NeuralSemanticEngine()

        loader.assert_called_once_with(
            MODEL_NAME,
            device="cpu",
            trust_remote_code=False,
            revision=MODEL_REVISION,
        )

    @patch("sentence_transformers.SentenceTransformer")
    def test_custom_model_supported(self, loader):
        NeuralSemanticEngine(model_name="custom/model")

        loader.assert_called_once_with(
            "custom/model",
            device="cpu",
            trust_remote_code=False,
        )

    @patch("sentence_transformers.SentenceTransformer")
    def test_injected_encoder_preserved(self, loader):
        encoder = Mock()

        engine = NeuralSemanticEngine(encoder=encoder)

        self.assertIs(engine.encoder, encoder)
        loader.assert_not_called()

    def test_revision_identity(self):
        self.assertEqual(
            MODEL_REVISION,
            "e8f8c211226b894fcb81acc59f3b34ba3efd5f42"
        )

    def test_revision_format(self):
        self.assertRegex(
            MODEL_REVISION,
            r"^[0-9a-f]{40}$"
        )


if __name__ == "__main__":
    unittest.main()
