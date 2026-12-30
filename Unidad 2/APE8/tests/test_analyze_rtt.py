import tempfile,unittest
from pathlib import Path
from scripts.analyze_rtt import analyze

class AnalyzeRttTests(unittest.TestCase):
 def test_capture_groups_transport_and_condition_only_from_input(self):
  contents=('run_id,message_id,type,frame_time_epoch,transport,condition\n'
            'n1,a,time_request,10,tcp,normal\n'
            'n1,a,time_response,10.25,tcp,normal\n'
            'j1,b,time_request,20,udp,jitter\n'
            'j1,b,time_response,20.5,udp,jitter\n'
            'n1,ack,ack,10.3,tcp,normal\n')
  with tempfile.TemporaryDirectory() as td:
   path=Path(td)/'capture.csv';path.write_text(contents); rows,summary=analyze(path,'capture','normal')
  self.assertEqual(len(rows),2);self.assertEqual({(s['transport'],s['condition']) for s in summary},{('tcp','normal'),('udp','jitter')})
  by_id={r['message_id']:r for r in rows};self.assertAlmostEqual(by_id['a']['rtt_capture_seconds'],.25);self.assertNotIn('ack',by_id)
 def test_logs_keep_application_transport_condition(self):
  with tempfile.TemporaryDirectory() as td:
   path=Path(td)/'run.jsonl';path.write_text('{"run_id":"r","message_id":"m","event":"sample","transport":"udp","condition":"jitter","rtt_seconds":0.04}\n')
   rows,summary=analyze(path,'logs','normal')
  self.assertEqual(rows[0]['condition'],'jitter');self.assertEqual(summary[0]['n'],1);self.assertEqual(summary[0]['metric'],'rtt_app_seconds')
 def test_capture_correlates_application_and_computes_difference(self):
  with tempfile.TemporaryDirectory() as td:
   capture=Path(td)/'capture.csv';capture.write_text('run_id,message_id,type,frame_time_epoch,transport,condition\nr,m,time_request,1,tcp,normal\nr,m,time_response,1.2,tcp,normal\n')
   logs=Path(td)/'pc2.jsonl';logs.write_text('{"run_id":"r","message_id":"m","event":"sample","transport":"tcp","condition":"normal","rtt_seconds":0.15}\n')
   rows,_=analyze(capture,'capture','normal',logs)
  self.assertAlmostEqual(rows[0]['difference_seconds'],.05)
