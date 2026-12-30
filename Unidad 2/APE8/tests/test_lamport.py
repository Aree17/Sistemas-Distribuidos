import threading,unittest
from ape08.lamport import LamportClock
class LamportTests(unittest.TestCase):
 def test_events(self):
  c=LamportClock(); self.assertEqual(c.local(),1); self.assertEqual(c.send(),2); self.assertEqual(c.receive(8),9); self.assertEqual(c.receive(2),10)
 def test_concurrent_serialization(self):
  c=LamportClock(); ts=[threading.Thread(target=c.local) for _ in range(200)]; [t.start() for t in ts]; [t.join() for t in ts]; self.assertEqual(c.value,200)
 def test_receive_less_or_greater(self):
  c=LamportClock(); self.assertEqual(c.receive(0),1); self.assertEqual(c.receive(20),21)
