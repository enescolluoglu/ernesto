import csv
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from ernesto_csv import HEADER, SAMPLE, read_csv, analyze, export


class CSVTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/"data.csv"

    def read(self, rows, sep=",", header=HEADER):
        with self.path.open("w",encoding="utf-8-sig",newline="") as f:
            csv.writer(f,delimiter=sep).writerows([header]+rows)
        return read_csv(self.path, {"tr","de","fr","es","it"})

    def test_sample(self):
        self.assertEqual(len(self.read(SAMPLE)),7)

    def test_semicolon(self):
        self.assertEqual(self.read(SAMPLE,";")[0]["target"],SAMPLE[0][2])

    def test_multiline(self):
        s='Hi, "Enes"\nWelcome.'
        self.assertEqual(self.read([["id",s,"Selam","TR"]])[0]["source"],s)

    def test_duplicate(self):
        with self.assertRaises(ValueError): self.read(SAMPLE*2)

    def test_blank(self):
        with self.assertRaises(ValueError): self.read([["id"," ","a","tr"]])

    def test_lang(self):
        with self.assertRaises(ValueError): self.read([["id","a","b","xx"]])

    def test_bad_columns(self):
        with self.assertRaises(ValueError): self.read([],header=HEADER[:-1]+["target"])

    def test_shape(self):
        with self.assertRaises(ValueError): self.read([["id","one"]])

    def test_empty_file(self):
        with self.assertRaises(ValueError): self.read([])

    def test_length(self):
        with self.assertRaises(ValueError): self.read([["id","a","x"*5001,"tr"]])

    def test_missing(self):
        engine = Mock()
        self.assertEqual(analyze(self.read(SAMPLE[-1:]),engine)[0]["status"],"missing_target")
        engine.assess.assert_not_called()

    def test_export(self):
        engine = Mock()
        issue = Mock()
        issue.to_dict.return_value = {"detector":"structural_rule"}
        engine.assess.side_effect = [[issue],[]]
        rows = self.read([["a","=1+2","b","tr"],SAMPLE[1],SAMPLE[-1]])
        results = analyze(rows,engine)
        folder, counts = export(results,self.path.parent)
        self.assertEqual(counts,dict(review_required=1,no_flags=1,missing_target=1))
        with (folder/"review.csv").open(encoding="utf-8-sig",newline="") as f:
            data = list(csv.DictReader(f))
        self.assertEqual(data[0]["source"],"'=1+2")
        self.assertEqual(data[0]["detectors"],"structural_rule")
        self.assertEqual(json.loads((folder/"report.json").read_text(encoding="utf8"))["results"][0]["source"],"=1+2")
