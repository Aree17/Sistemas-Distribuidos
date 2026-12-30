import json,socket,threading,unittest,time
from ape08.common import send_frame,recv_frame,control_listener
from ape08.cristian import probe
class ProtocolTests(unittest.TestCase):
 def test_partial_tcp_frame(self):
  a,b=socket.socketpair()
  def writer():
   for x in (b'{"a":',b'1}',b'\n'): a.sendall(x)
  t=threading.Thread(target=writer); t.start(); self.assertEqual(recv_frame(b),{'a':1}); t.join(); a.close(); b.close()
 def test_local_roundtrip(self):
  a,b=socket.socketpair(); send_frame(a,{'hello':'mundo'}); self.assertEqual(recv_frame(b),{'hello':'mundo'}); a.close(); b.close()
 def test_cristian_tcp_loopback_no_clock_change(self):
  srv=socket.socket(); srv.bind(('127.0.0.1',0)); srv.listen(); port=srv.getsockname()[1]
  def once():
   c,_=srv.accept()
   with c:
    req=recv_frame(c); send_frame(c,{**req,'type':'time_response','src':'pc1','dst':'pc2','t2_epoch':time.time()})
   srv.close()
  t=threading.Thread(target=once); t.start(); result=probe('127.0.0.1',port,'pc2','pc1','tcp','test'); t.join()
  self.assertGreaterEqual(result['rtt_seconds'],0); self.assertTrue(result['message_id'])
 def test_cristian_rejects_wrong_id(self):
  srv=socket.socket(); srv.bind(('127.0.0.1',0)); srv.listen(); port=srv.getsockname()[1]
  def once():
   c,_=srv.accept()
   with c:
    req=recv_frame(c); send_frame(c,{**req,'type':'time_response','message_id':'wrong','src':'pc1','dst':'pc2','t2_epoch':time.time()})
   srv.close()
  t=threading.Thread(target=once); t.start()
  with self.assertRaises(ValueError): probe('127.0.0.1',port,'pc2','pc1','tcp','test')
  t.join()
 def test_cristian_udp_timeout(self):
  srv=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);srv.bind(('127.0.0.1',0));port=srv.getsockname()[1]
  with self.assertRaises(socket.timeout): probe('127.0.0.1',port,'pc2','pc1','udp','test',timeout=.05)
  srv.close()
 def test_readiness_gate_does_not_use_algorithm_listener(self):
  probe_sock=socket.socket();probe_sock.bind(('127.0.0.1',0));port=probe_sock.getsockname()[1];probe_sock.close()
  ready=threading.Event();start=threading.Event();stop=threading.Event();t=threading.Thread(target=control_listener,args=('127.0.0.1',port,ready,start,stop),daemon=True);t.start()
  def command(text):
   with socket.create_connection(('127.0.0.1',port),timeout=1) as c:c.sendall((text+'\n').encode());return c.recv(64).decode().strip()
  try:
   self.assertEqual(command('READY'),'WAIT');ready.set();self.assertEqual(command('READY'),'READY');self.assertEqual(command('START'),'STARTED');self.assertTrue(start.wait(.1))
  finally:stop.set();t.join(1)
