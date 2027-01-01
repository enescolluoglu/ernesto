import unittest

from ernesto_neural import (
    cosine_similarity,
    NeuralSemanticEngine
)


class MockEncoder:

    def __init__(self, vectors):
        self.vectors = vectors

    def encode(self, texts, **kwargs):
        return self.vectors


class NeuralTests(unittest.TestCase):

    def test_identical_vectors(self):
        self.assertAlmostEqual(
            cosine_similarity([1, 0], [1, 0]), 1
        )

    def test_orthogonal_vectors(self):
        self.assertAlmostEqual(
            cosine_similarity([1, 0], [0, 1]), 0
        )

    def test_opposite_vectors(self):
        self.assertAlmostEqual(
            cosine_similarity([1, 0], [-1, 0]), -1
        )

    def test_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            cosine_similarity([1], [1, 0])

    def test_zero_vector(self):
        with self.assertRaises(ValueError):
            cosine_similarity([0, 0], [1, 0])

    def test_nonfinite_vector(self):
        with self.assertRaises(ValueError):
            cosine_similarity([float("nan")], [1])

    def test_low_similarity(self):
        engine = NeuralSemanticEngine(
            encoder=MockEncoder([[1, 0], [0, 1]])
        )
        self.assertTrue(
            engine.assess("Hello", "Merhaba").review_required
        )

    def test_high_similarity(self):
        engine = NeuralSemanticEngine(
            encoder=MockEncoder([[1, 0], [1, 0]])
        )
        self.assertFalse(
            engine.assess("Hello", "Merhaba").review_required
        )

    def test_invalid_threshold(self):
        with self.assertRaises(ValueError):
            NeuralSemanticEngine(
                threshold=2,
                encoder=MockEncoder([])
            )

    def test_empty_input(self):
        engine = NeuralSemanticEngine(
            encoder=MockEncoder([])
        )
        with self.assertRaises(ValueError):
            engine.assess("", "Merhaba")


if __name__ == "__main__":
    unittest.main()
