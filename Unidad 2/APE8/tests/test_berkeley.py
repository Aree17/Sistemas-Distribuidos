import contextlib,io,socket,threading,unittest
from unittest.mock import patch
from ape08.berkeley import calculate,normalize,coordinator
from ape08.common import recv_frame,send_frame
class BerkeleyTests(unittest.TestCase):
 def test_five_and_zero_sum(self):
  mean,d=calculate([8,9,10,11,12]); self.assertEqual(mean,10); self.assertEqual(sum(d),0)
 def test_reject_missing(self):
  with self.assertRaises(ValueError): calculate([1,2,3,4])
 def test_compensate_rtt_and_elapsed(self): self.assertEqual(normalize(10,.2,.5),10.6)
 def test_five_node_simulated_round_and_post_verification(self):
  names=[f"pc{i}" for i in range(1,6)]; sockets=[];ports=[];clocks={n:[1000+o] for n,o in zip(names,[0,12,-8,5,-3])}; stop=threading.Event()
  for _ in range(5):
   s=socket.socket();s.bind(('127.0.0.1',0));s.listen();s.settimeout(.1);sockets.append(s);ports.append(s.getsockname()[1])
  def server(i):
   name=names[i];srv=sockets[i]
   while not stop.is_set():
    try:c,_=srv.accept()
    except socket.timeout:continue
    except OSError:return
    with c:
     try:
      m=recv_frame(c)
      if m['type']=='poll': out={**m,'type':'time_response','src':name,'dst':m['src'],'epoch':clocks[name][0]}
      else:
       clocks[name][0]+=m['delta_seconds'];out={**m,'type':'adjustment_ack','src':name,'dst':m['src'],'applied':False}
      send_frame(c,out)
     except Exception:pass
  ts=[threading.Thread(target=server,args=(i,),daemon=True) for i in range(5)];[t.start() for t in ts]
  cfg={'order':names,'nodes':{n:{'host':'127.0.0.1','berkeley_port':ports[i]} for i,n in enumerate(names)}}
  class Quiet:
   def info(self,*args):pass
  try:
   with patch('ape08.berkeley.setup_log',return_value=Quiet()),contextlib.redirect_stdout(io.StringIO()):
    result=coordinator('pc1',cfg,ports[0],'unit-berkeley',False,True,local_epoch=lambda:1000.0)
   self.assertEqual(len(result['confirmed']),5);self.assertLess(result['dispersion_after_seconds'],result['dispersion_before_seconds'])
  finally:
   stop.set()
   for s in sockets:s.close()
   for t in ts:t.join(1)
