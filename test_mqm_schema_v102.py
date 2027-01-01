import unittest
import tempfile
import csv
from pathlib import Path
from ernesto_external_mqm import read


class MQMSchemaTests(unittest.TestCase):

    def test_current_schema(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "test.tsv"

            with path.open(
                "w", encoding="utf-8", newline=""
            ) as f:

                writer = csv.writer(f, delimiter="\t")

                writer.writerow([
                    "system", "doc", "doc_id",
                    "seg_id", "rater", "source",
                    "target", "category", "severity"
                ])

                for rater in ("A", "B"):

                    writer.writerow([
                        "sys", "doc", "1", "1", rater,
                        "Save the file.",
                        "Datei speichern.",
                        "no-error", "neutral"
                    ])

                    writer.writerow([
                        "sys", "doc", "1", "2", rater,
                        "Delete the file.",
                        "Datei speichern.",
                        "Accuracy/Mistranslation",
                        "major"
                    ])

            rows, metadata = read(path)

            self.assertEqual(len(rows), 2)

            self.assertEqual(
                {r["expected_error"] for r in rows},
                {True, False}
            )


if __name__ == "__main__":
    unittest.main()
