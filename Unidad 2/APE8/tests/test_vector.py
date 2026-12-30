import threading,unittest
from ape08.vector import VectorClock,compare
class VectorTests(unittest.TestCase):
 def test_increment_merge_and_copy(self):
  c=VectorClock(3,1); sent=c.send(); self.assertEqual(sent,[0,1,0]); sent[1]=99; self.assertEqual(c.value,[0,1,0]); self.assertEqual(c.receive([2,0,4]),[2,2,4])
 def test_order_concurrent_equal(self):
  self.assertEqual(compare([1,0],[1,2]),'before'); self.assertEqual(compare([1,0],[0,1]),'concurrent'); self.assertEqual(compare([1,1],[1,1]),'equal')
 def test_bad_length_and_threading(self):
  c=VectorClock(5,0)
  with self.assertRaises(ValueError): c.receive([1])
  ts=[threading.Thread(target=c.local) for _ in range(100)]; [t.start() for t in ts]; [t.join() for t in ts]; self.assertEqual(c.value[0],100)
