import unittest
from benchmark_v05 import metrics,evaluate,ROOT
import json
class BenchmarkChecks(unittest.TestCase):
 def test_metrics(self):
  self.assertEqual(metrics([True,True,False,False],[True,False,True,False])['F1'],.5)
 def test_zero(self):
  self.assertEqual(metrics([False],[False])['F1'],0)
 def test_length(self):
  with self.assertRaises(ValueError): metrics([True],[])
 def test_benchmark(self):
  data=json.loads((ROOT/'benchmark.json').read_text()); scores,rows=evaluate(data); self.assertEqual(len(rows),36); self.assertEqual(sum(scores['v0.3'][k] for k in ('TP','FP','FN','TN')),36)
