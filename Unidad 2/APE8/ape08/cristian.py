"""Cristian: sondeo UTC por TCP/UDP, simulación por defecto."""
import argparse, json, socket, threading, time, uuid
from .common import load_config, node_info, message, send_frame, recv_frame, recv_datagram, setup_log, log_event, guarded_apply

def estimate(t1, t2, t3, m1, m3):
    rtt=(m3-m1)/1e9
    if rtt < 0: raise ValueError("RTT monótono negativo")
    delay=rtt/2; target=t2+delay
    return {"rtt_seconds":rtt,"delay_seconds":delay,"target_epoch":target,"offset_seconds":target-t3}

def serve(node, transport, bind, port, run_id):
    logger=setup_log("cristian",node,run_id); stop=threading.Event(); workers=[]
    def answer(req, peer, send):
        if req.get("algorithm")!="cristian" or req.get("type")!="time_request" or req.get("dst")!=node: raise ValueError("solicitud inválida")
        t2=time.time_ns()/1e9
        resp={**req,"type":"time_response","src":node,"dst":req["src"],"t2_epoch":t2}
        send(resp); log_event(logger,run_id=run_id,message_id=req["message_id"],node=node,event="time_response",direction="out",t2_epoch=t2)
    def tcp_loop():
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind((bind,port)); s.listen(); s.settimeout(.5)
            while not stop.is_set():
                try: c,_=s.accept()
                except socket.timeout: continue
                with c:
                    try: req=recv_frame(c); answer(req,None,lambda x:send_frame(c,x))
                    except Exception as e: print(f"TCP solicitud inválida: {e}")
    def udp_loop():
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
            s.bind((bind,port)); s.settimeout(.5)
            while not stop.is_set():
                try: req,addr=recv_datagram(s); answer(req,addr,lambda x:s.sendto(json.dumps(x).encode(),addr))
                except socket.timeout: continue
                except Exception as e: print(f"UDP solicitud inválida: {e}")
    if transport in ("tcp","both"):
        t=threading.Thread(target=tcp_loop,daemon=True); t.start(); workers.append(t)
    if transport in ("udp","both"):
        t=threading.Thread(target=udp_loop,daemon=True); t.start(); workers.append(t)
    print(f"Cristian server {node} escuchando {transport} {bind}:{port}; Ctrl-C para detener")
    try:
        while True: time.sleep(1)
    except KeyboardInterrupt: stop.set()

def probe(host,port,node,server,transport,run_id,timeout=3):
    mid=uuid.uuid4().hex; req=message("cristian","time_request",run_id,node,server,message_id=mid)
    if transport=="tcp":
        s=socket.create_connection((host,port),timeout); s.settimeout(timeout)
        try:
            m1=time.monotonic_ns(); t1=time.time_ns()/1e9; req["t1_epoch"]=t1; send_frame(s,req)
            resp=recv_frame(s); t3=time.time_ns()/1e9; m3=time.monotonic_ns()
        finally: s.close()
    else:
        s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.settimeout(timeout)
        try:
            m1=time.monotonic_ns(); t1=time.time_ns()/1e9; req["t1_epoch"]=t1; s.sendto(json.dumps(req).encode(),(host,port))
            resp,addr=recv_datagram(s); t3=time.time_ns()/1e9; m3=time.monotonic_ns()
        finally: s.close()
        if addr[0]!=host: raise ValueError("origen UDP inesperado")
    if resp.get("type")!="time_response" or resp.get("message_id")!=mid or resp.get("src")!=server: raise ValueError("respuesta no correlacionada")
    return {"message_id":mid,"t1_epoch":t1,"t2_epoch":resp["t2_epoch"],"t3_epoch":t3,**estimate(t1,resp["t2_epoch"],t3,m1,m3)}

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="mode",required=True)
    s=sub.add_parser("server"); c=sub.add_parser("client")
    for q in (s,c): q.add_argument("--node",required=True); q.add_argument("--config",default=None); q.add_argument("--bind",default=None); q.add_argument("--port",type=int)
    s.add_argument("--transport",choices=["tcp","udp","both"],default="both"); s.add_argument("--run-id",default="c01")
    c.add_argument("--server",default="pc1"); c.add_argument("--transport",choices=["tcp","udp"],default="udp"); c.add_argument("--condition",choices=["normal","jitter"],default="normal"); c.add_argument("--samples",type=int,default=1); c.add_argument("--interval",type=float,default=0); c.add_argument("--apply",action="store_true"); c.add_argument("--verify",action="store_true"); c.add_argument("--run-id",default="c01")
    a=p.parse_args(); cfg=load_config(a.config) if a.config else load_config(); port=a.port or cfg["ports"]["cristian_"+a.transport] if a.mode=="server" else a.port or cfg["ports"]["cristian_"+a.transport]
    if a.mode=="server": serve(a.node,a.transport,a.bind or node_info(cfg,a.node)["host"],port,a.run_id); return
    if a.samples<1 or a.interval<0 or (a.apply and a.samples!=1): p.error("samples>=1; --apply exige --samples 1")
    info=node_info(cfg,a.server); logger=setup_log("cristian",a.node,a.run_id)
    for i in range(a.samples):
        r=probe(info["host"],port,a.node,a.server,a.transport,a.run_id)
        if a.apply:
            before=time.monotonic_ns(); guarded_apply(a.node,r["target_epoch"]); r["apply_seconds"]=(time.monotonic_ns()-before)/1e9
            if a.verify:
                check=probe(info["host"],port,a.node,a.server,a.transport,a.run_id)
                r["verification_residual_seconds"]=check["offset_seconds"]
        log_event(logger, run_id=a.run_id, node=a.node, event="sample", transport=a.transport, condition=a.condition, **r); print(json.dumps(r, indent=2))
        if i+1<a.samples: time.sleep(a.interval)
    if a.verify and not a.apply: print("--verify sin --apply: no se ajustó el reloj; la muestra es la estimación de offset actual.")
if __name__=="__main__": main()
