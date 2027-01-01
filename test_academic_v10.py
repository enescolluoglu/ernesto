import unittest
import csv
import tempfile
from collections import Counter
from pathlib import Path
from ernesto_research_corpus import generate
from ernesto_academic import metrics, calibrate, predict, review_queue, summarize
from ernesto_external_mqm import read
from ernesto_annotation_agreement import compare
from ernesto_repair_research import evaluate, CASES

class AcademicTests(unittest.TestCase):
    def test_size(self):
        self.assertEqual(len(generate()),500)

    def test_balance(self):
        self.assertEqual(set(Counter((r["language"],r["expected_error"]) for r in generate()).values()),{50})

    def test_split(self):
        a,b=([r for r in generate() if r["split"]==s] for s in ("calibration","challenge"))
        self.assertEqual((len(a),len(b)),(200,300))
        for key in ("source","family","group","id"):
            self.assertFalse({r[key] for r in a}&{r[key] for r in b})

    def test_pairs(self):
        for key,num in Counter((r["group"],r["language"]) for r in generate()).items():
            self.assertEqual(num,2)

    def test_metrics(self):
        m=metrics([True,True,False,False],[True,False,True,False])
        self.assertEqual((m["TP"],m["TN"],m["FP"],m["FN"]),(1,1,1,1))
        self.assertEqual(m["f1"],0.5)

    def test_empty_denominator(self):
        self.assertIsNone(metrics([False],[False])["recall"])

    def test_mismatch(self):
        with self.assertRaises(ValueError):metrics([True],[])

    def test_threshold(self):
        a=[dict(split="calibration",expected_error=gold,base_detectors=[],polarity=False,
                neural_flag=sim<0.65,similarity=sim) for gold,sim in [(True,.51),(False,.79)]]
        threshold,_=calibrate(a)
        self.assertEqual(threshold,.55)
        self.assertTrue(predict(a[0],threshold)["hybrid_calibrated"])
        self.assertFalse(predict(a[1],threshold)["hybrid_calibrated"])

    def test_no_challenge_tuning(self):
        with self.assertRaises(ValueError):calibrate([{"split":"challenge"}])

    def test_blind_queue(self):
        rows=generate()[:4]
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"blind.csv"
            mapping=review_queue(p,rows)
            self.assertEqual(set(mapping.values()),{r["id"] for r in rows})
            with p.open(encoding="utf-8-sig",newline="") as f:
                a=list(csv.DictReader(f))
            self.assertEqual(set(mapping),{r["id"] for r in a})
            self.assertTrue(all(not r["has_error"] and not r["category"] and not r["severity"] for r in a))
            self.assertFalse(set(mapping)&set(mapping.values()))

    def test_external_consensus(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.tsv"
            with p.open("w",newline="",encoding="utf8") as f:
                w=csv.writer(f,delimiter="\t")
                w.writerow(["system","doc","docSegId","source","target","rater","category","severity"])
                for idx,source,labels in [(1,"A",["minor","major"]),(2,"B",["neutral","neutral"]),(3,"C",["major","neutral"]),(4,"D",["minor"])]:
                    for i,label in enumerate(labels):
                        w.writerow(["sys","doc",idx,source,"<v>Z</v>",str(i),"Accuracy" if label!="neutral" else "no-error",label])
            rows,meta=read(p)
            self.assertEqual(len(rows),2)
            self.assertEqual({r["expected_error"] for r in rows},{True,False})
            self.assertEqual(meta["excluded_pairs"],2)
            self.assertTrue(all(r["target"]=="Z" for r in rows))

    def test_agreement(self):
        m=compare({"a":True,"b":False,"c":None},{"a":True,"b":False,"c":True})
        self.assertEqual((m["paired"],m["excluded"],m["kappa"]),(2,1,1.0))

    def test_agreement_mismatch(self):
        with self.assertRaises(ValueError):compare({"a":True},{"b":False})

    def test_repair_invariants(self):
        class Engine:
            def assess(self,i,s,t,l):
                return dict(status="no_supported_proposal",proposal=None,final_translation=t,review_required=True)
        r=evaluate(Engine())
        self.assertEqual(len(r["records"]),len(CASES))
        self.assertTrue(r["no_automatic_changes"])

    def test_repair_rejects_automatic_change(self):
        class Engine:
            def assess(self,i,s,t,l):
                return dict(status="proposed",proposal="changed",final_translation="changed",review_required=True)
        with self.assertRaises(AssertionError):evaluate(Engine())

if __name__=="__main__":unittest.main()
