"""Relojes lógicos de Lamport con listeners TCP y escenario reproducible."""
import argparse, random, socket, threading, time
from .common import *

class LamportClock:
    def __init__(self): self.value=0; self.lock=threading.Lock()
    def local(self):
        with self.lock: self.value+=1; return self.value
    def send(self): return self.local()
    def receive(self,remote):
        with self.lock: self.value=max(self.value,remote)+1; return self.value

def main():
    p=argparse.ArgumentParser(); p.add_argument("mode",choices=["node"]); p.add_argument("--node",required=True); p.add_argument("--scenario",default="all"); p.add_argument("--run-id",default="l01"); p.add_argument("--duration",type=float,default=30); p.add_argument("--start-delay",type=float,default=8); p.add_argument("--wait-for-start",action="store_true"); p.add_argument("--start-timeout",type=float,default=30); p.add_argument("--ready-port",type=int); p.add_argument("--config"); p.add_argument("--bind"); p.add_argument("--port",type=int); p.add_argument("--seed",type=int,default=8); a=p.parse_args()
    cfg=load_config(a.config) if a.config else load_config(); host=a.bind or node_info(cfg,a.node)["host"]; port=a.port or cfg["ports"]["lamport"]; ready_port=a.ready_port or port+1000; clock=LamportClock(); logger=setup_log("lamport",a.node,a.run_id); stop=threading.Event(); listener_ready=threading.Event(); start_event=threading.Event()
    def listen():
        with socket.socket() as srv:
            srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); srv.bind((host,port)); srv.listen(); srv.settimeout(.5); listener_ready.set()
            while not stop.is_set():
                try: c,_=srv.accept()
                except socket.timeout: continue
                threading.Thread(target=receive,args=(c,),daemon=True).start()
    def receive(c):
        with c:
            try:
                msg=recv_frame(c)
                if msg.get("algorithm")!="lamport" or msg.get("dst")!=a.node or not isinstance(msg.get("logical_time"),int) or msg["logical_time"]<1: raise ValueError("payload inválido")
                before=clock.value; after=clock.receive(msg["logical_time"]); log_event(logger,run_id=a.run_id,message_id=msg["message_id"],node=a.node,event="receive",src=msg["src"],clock_before=before,clock_after=after,received_time=msg["logical_time"]); send_frame(c,{**msg,"type":"ack","src":a.node,"dst":msg["src"],"logical_time":after})
            except Exception as e: print(f"recepción fallida: {e}")
    listener_thread=threading.Thread(target=listen,daemon=True); listener_thread.start()
    control_thread=threading.Thread(target=control_listener,args=(host,ready_port,listener_ready,start_event,stop),daemon=True); control_thread.start()
    deadline=time.monotonic()+a.start_timeout
    while not listener_ready.is_set() and time.monotonic()<deadline: time.sleep(.02)
    if not listener_ready.is_set(): raise SystemExit(f"timeout iniciando listener {a.node}:{host}:{port}")
    print(f"{a.node} listener listo en {host}:{port}; control {ready_port}",flush=True)
    if a.wait_for_start:
        if not start_event.wait(a.start_timeout): raise SystemExit("timeout esperando START coordinado")
    else: time.sleep(a.start_delay)
    run_started=time.monotonic()
    random.seed(a.seed+int(a.node[2:]))
    if a.scenario=="all":
        peers=[n for n in cfg["order"] if n!=a.node]; random.shuffle(peers)
        for i,dst in enumerate(peers[:3]):
            local_before=clock.value; local_after=clock.local(); req=message("lamport","event",a.run_id,a.node,dst,logical_time=0,text=f"mensaje-{i+1}")
            log_event(logger,run_id=a.run_id,message_id=req["message_id"]+":local",node=a.node,event="local",clock_before=local_before,clock_after=local_after)
            send_before=clock.value; stamp=clock.send(); req["logical_time"]=stamp
            log_event(logger,run_id=a.run_id,message_id=req["message_id"],node=a.node,event="send",dst=dst,clock_before=send_before,clock_after=stamp)
            ack=tcp_exchange(node_info(cfg,dst)["host"],port,req); print(f"send {a.node}->{dst} L={stamp} ack={ack.get('logical_time')}")
    remaining=max(0,a.duration-(time.monotonic()-run_started)); time.sleep(remaining); stop.set()
if __name__=="__main__": main()
