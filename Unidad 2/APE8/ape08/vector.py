"""Vectores de tiempo y escenario de concurrencia pc1/pc2 -> pc3."""
import argparse, socket, threading, time
from .common import *

class VectorClock:
    def __init__(self,size,index): self.value=[0]*size; self.index=index; self.lock=threading.Lock()
    def local(self):
        with self.lock: self.value[self.index]+=1; return self.value.copy()
    send=local
    def receive(self,remote):
        if not isinstance(remote,list) or len(remote)!=len(self.value) or any(type(x)is not int or x<0 for x in remote): raise ValueError("vector inválido")
        with self.lock: self.value=[max(x,y) for x,y in zip(self.value,remote)]; self.value[self.index]+=1; return self.value.copy()
def compare(a,b):
    if len(a)!=len(b): raise ValueError("longitudes distintas")
    if a==b:return "equal"
    if all(x<=y for x,y in zip(a,b)):return "before"
    if all(y<=x for x,y in zip(a,b)):return "after"
    return "concurrent"

def main():
    p=argparse.ArgumentParser(); p.add_argument("mode",choices=["node"]); p.add_argument("--node",required=True); p.add_argument("--scenario",default="concurrency"); p.add_argument("--run-id",default="v01"); p.add_argument("--duration",type=float,default=30); p.add_argument("--start-delay",type=float,default=8); p.add_argument("--wait-for-start",action="store_true"); p.add_argument("--start-timeout",type=float,default=30); p.add_argument("--ready-port",type=int); p.add_argument("--config"); p.add_argument("--bind"); p.add_argument("--port",type=int); a=p.parse_args()
    cfg=load_config(a.config) if a.config else load_config(); index=cfg["order"].index(a.node); host=a.bind or node_info(cfg,a.node)["host"]; port=a.port or cfg["ports"]["vector"]; ready_port=a.ready_port or port+1000; clock=VectorClock(5,index); logger=setup_log("vector",a.node,a.run_id); stop=threading.Event(); listener_ready=threading.Event(); start_event=threading.Event(); received=[]; received_lock=threading.Lock()
    def handle(c):
        with c:
            try:
                m=recv_frame(c)
                if m.get("algorithm")!="vector" or m.get("dst")!=a.node or not isinstance(m.get("vector"),list): raise ValueError("payload vectorial inválido")
                before=clock.value.copy(); after=clock.receive(m["vector"])
                with received_lock: received.append((m["src"],m["vector"],m["message_id"]))
                log_event(logger,run_id=a.run_id,message_id=m["message_id"],node=a.node,event="receive",src=m["src"],vector_before=before,vector_received=m["vector"],vector_after=after); send_frame(c,{**m,"type":"ack","src":a.node,"dst":m["src"],"vector":after})
            except Exception as e: print(f"recepción fallida: {e}")
    def listen():
        with socket.socket() as srv:
            srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); srv.bind((host,port)); srv.listen(); srv.settimeout(.5); listener_ready.set()
            while not stop.is_set():
                try:c,_=srv.accept()
                except socket.timeout:continue
                threading.Thread(target=handle,args=(c,),daemon=True).start()
    listener_thread=threading.Thread(target=listen,daemon=True); listener_thread.start()
    threading.Thread(target=control_listener,args=(host,ready_port,listener_ready,start_event,stop),daemon=True).start()
    deadline=time.monotonic()+a.start_timeout
    while not listener_ready.is_set() and time.monotonic()<deadline: time.sleep(.02)
    if not listener_ready.is_set(): raise SystemExit(f"timeout iniciando listener {a.node}:{host}:{port}")
    print(f"{a.node} listener listo en {host}:{port}; control {ready_port}",flush=True)
    if a.wait_for_start:
        if not start_event.wait(a.start_timeout): raise SystemExit("timeout esperando START coordinado")
    else: time.sleep(a.start_delay)
    run_started=time.monotonic()
    if a.scenario=="concurrency" and a.node in ("pc1","pc2"):
        vec=clock.send(); dst="pc3"; m=message("vector","event",a.run_id,a.node,dst,vector=vec,text="evento concurrente")
        log_event(logger,run_id=a.run_id,message_id=m["message_id"],node=a.node,event="send",dst=dst,vector=vec); tcp_exchange(node_info(cfg,dst)["host"],port,m)
    if a.scenario=="concurrency" and a.node=="pc3":
        deadline=time.monotonic()+a.duration
        while True:
            with received_lock: complete=len(received)>=2
            if complete or time.monotonic()>=deadline: break
            time.sleep(.05)
        with received_lock: snapshot=list(received)
        independent=[x for x in snapshot if x[0] in ("pc1","pc2")]
        if len(independent)==2:
            relation=compare(independent[0][1],independent[1][1]); print(f"{independent[0][0]} {independent[0][1]} vs {independent[1][0]} {independent[1][1]}: {'A||B' if relation=='concurrent' else relation}")
            log_event(logger,run_id=a.run_id,message_id="comparison",node=a.node,event="comparison",message_ids=[x[2] for x in independent],vectors=[x[1] for x in independent],relation=relation)
            if relation!="concurrent": raise RuntimeError("los dos eventos no resultaron concurrentes")
            vec=clock.send(); m=message("vector","event",a.run_id,a.node,"pc4",vector=vec,text="evento causal posterior"); tcp_exchange(node_info(cfg,"pc4")["host"],port,m)
        else: raise SystemExit(f"incompleto: pc3 recibió {len(independent)}/2 eventos de pc1/pc2")
    time.sleep(max(0,a.duration-(time.monotonic()-run_started))); stop.set()
if __name__=="__main__":main()
