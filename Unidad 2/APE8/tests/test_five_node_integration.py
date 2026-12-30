"""Integraciones loopback deterministas; no representan mediciones de VMs."""
import json,socket,threading,time,unittest
from ape08.common import recv_frame,send_frame
from ape08.lamport import LamportClock
from ape08.vector import VectorClock,compare

class FiveNodeLoopbackTests(unittest.TestCase):
 def setUp(self):
  self.names=[f"pc{i}" for i in range(1,6)]; self.listeners=[]; self.threads=[]; self.stop=threading.Event(); self.ready=[threading.Event() for _ in self.names]; self.ports=[]; self.lamports=[LamportClock() for _ in self.names]; self.vectors=[VectorClock(5,i) for i in range(5)]; self.received=[]; self.lock=threading.Lock()
  for i in range(5):
   s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind(('127.0.0.1',0)); s.listen(); s.settimeout(.1); self.listeners.append(s); self.ports.append(s.getsockname()[1])
  for i in range(5):
   t=threading.Thread(target=self._listen,args=(i,),daemon=True);t.start();self.threads.append(t)
  self.assertTrue(all(e.wait(2) for e in self.ready))
 def tearDown(self):
  self.stop.set()
  for s in self.listeners:s.close()
  for t in self.threads:t.join(1)
 def _listen(self,i):
  self.ready[i].set(); s=self.listeners[i]
  while not self.stop.is_set():
   try:c,_=s.accept()
   except socket.timeout:continue
   except OSError:return
   with c:
    try:
     m=recv_frame(c)
     if m['algorithm']=='lamport':
      before=self.lamports[i].value; after=self.lamports[i].receive(m['logical_time']); result={'logical_time':after,'before':before,'remote':m['logical_time']}
     else:
      after=self.vectors[i].receive(m['vector']); result={'vector':after}
     with self.lock:self.received.append((m['algorithm'],m['message_id'],i,result))
     send_frame(c,{**m,'type':'ack','src':self.names[i],'dst':m['src'],**result})
    except Exception as e:
     with self.lock:self.received.append(('error',str(e),i,{}))
 def _exchange(self,src,dst,body):
  with socket.create_connection(('127.0.0.1',self.ports[dst]),timeout=2) as c:
   c.settimeout(2);send_frame(c,{**body,'src':self.names[src],'dst':self.names[dst]});return recv_frame(c)
 def test_lamport_five_nodes_15_correlated_pairs(self):
  sends={};
  for i in range(5):
   destinations=[j for j in range(5) if j!=i][:3]
   for k,dst in enumerate(destinations):
    self.lamports[i].local();stamp=self.lamports[i].send();mid=f"l-{i}-{k}";sends[mid]=(i,dst,stamp)
    ack=self._exchange(i,dst,{'algorithm':'lamport','type':'event','run_id':'loop','message_id':mid,'logical_time':stamp})
    self.assertEqual(ack['type'],'ack')
  events=[x for x in self.received if x[0]=='lamport']; self.assertEqual(len(sends),15);self.assertEqual(len(events),15)
  self.assertEqual({x[1] for x in events},set(sends))
  for _,mid,dst,r in events:
   self.assertGreater(r['logical_time'],r['remote']);self.assertGreater(r['logical_time'],r['before']);self.assertEqual(sends[mid][1],dst)
 def test_vector_independent_events_are_concurrent(self):
  ids=[];vectors=[]
  for i in (0,1):
   v=self.vectors[i].send();mid=f"v-{i}";ids.append(mid);vectors.append(v)
   self._exchange(i,2,{'algorithm':'vector','type':'event','run_id':'loop','message_id':mid,'vector':v})
  self.assertEqual(compare(*vectors),'concurrent'); self.assertEqual(vectors,[[1,0,0,0,0],[0,1,0,0,0]])
  rec=[x for x in self.received if x[0]=='vector' and x[2]==2]
  self.assertEqual({x[1] for x in rec},set(ids));self.assertEqual(len(rec),2)
  self.assertEqual(self.vectors[2].value,[1,1,2,0,0])

if __name__=='__main__':unittest.main()
