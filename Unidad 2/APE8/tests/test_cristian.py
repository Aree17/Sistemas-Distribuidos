import unittest
from ape08.cristian import estimate
class CristianTests(unittest.TestCase):
 def test_known_rtt_and_positive_offset(self):
  r=estimate(100,101,100.9,0,200_000_000); self.assertAlmostEqual(r['rtt_seconds'],.2); self.assertAlmostEqual(r['offset_seconds'],.2)
 def test_negative_offset(self): self.assertAlmostEqual(estimate(5,4,5.2,0,0)['offset_seconds'],-1.2)
 def test_monotonic_only_rtt(self): self.assertAlmostEqual(estimate(1e9,1.2,1e9+99,10,100_000_010)['rtt_seconds'],.1)
 def test_negative_rtt_rejected(self):
  with self.assertRaises(ValueError): estimate(0,0,0,3,2)
