"""Berkeley con ronda de cálculo, ajustes y verificación compensada."""
import argparse, math, socket, threading, time
from .common import *

def normalize(reading, rtt_seconds, elapsed_seconds=0):
    return reading + rtt_seconds/2 + elapsed_seconds

def calculate(readings):
    if len(readings)!=5: raise ValueError("se requieren exactamente cinco nodos")
    mean=sum(readings)/5
    return mean,[mean-x for x in readings]

def dispersion(readings):
    if len(readings)!=5: raise ValueError("dispersión requiere cinco nodos")
    return max(readings)-min(readings)

def worker(node,bind,port,run_id,apply):
    logger=setup_log("berkeley",node,run_id); applied=set(); simulated_offset=0.0; offset_lock=threading.Lock()
    with socket.socket() as srv:
        srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); srv.bind((bind,port)); srv.listen(); srv.settimeout(.5)
        print(f"Berkeley worker {node} en {bind}:{port}",flush=True)
        while True:
            try: c,_=srv.accept()
            except socket.timeout: continue
            c.settimeout(3)
            with c:
                try:
                    req=recv_frame(c)
                    if req.get("algorithm")!="berkeley" or req.get("dst")!=node or not isinstance(req.get("message_id"),str): raise ValueError("sobre inválido")
                    if req.get("type")=="poll":
                        with offset_lock: epoch=time.time_ns()/1e9+simulated_offset
                        resp={**req,"type":"time_response","src":node,"dst":req["src"],"epoch":epoch}; send_frame(c,resp)
                        log_event(logger,run_id=req["run_id"],message_id=req["message_id"],node=node,event="time_response",direction="out",epoch=epoch)
                    elif req.get("type")=="adjustment":
                        rid=req.get("round_id"); delta=req.get("delta_seconds")
                        if not isinstance(rid,str) or rid in applied: raise ValueError("round_id inválido o duplicado")
                        if isinstance(delta,bool) or not isinstance(delta,(int,float)) or not math.isfinite(delta): raise ValueError("delta inválido")
                        if apply: guarded_apply(node,time.time()+delta)
                        else:
                            with offset_lock: simulated_offset+=float(delta)
                        applied.add(rid)
                        log_event(logger,run_id=req["run_id"],message_id=req["message_id"],node=node,event="adjustment_ack",round_id=rid,delta_seconds=delta,applied=apply)
                        send_frame(c,{**req,"type":"adjustment_ack","src":node,"dst":req["src"],"applied":apply})
                    else: raise ValueError("tipo Berkeley desconocido")
                except Exception as e:
                    print(f"worker {node}: {e}",flush=True)

def sample_round(node,names,cfg,port,run_id,local_offset=0.0,local_epoch=None):
    raw=[]
    for name in names:
        if name==node:
            mono=time.monotonic_ns(); epoch=(local_epoch() if local_epoch else time.time_ns()/1e9)+local_offset; raw.append((epoch,0.0,mono)); continue
        info=node_info(cfg,name); node_port=info.get("berkeley_port",port); t0=time.monotonic_ns()
        req=message("berkeley","poll",run_id,node,name)
        resp=tcp_exchange(info["host"],node_port,req)
        t1=time.monotonic_ns()
        if (resp.get("algorithm")!="berkeley" or resp.get("type")!="time_response" or
            resp.get("message_id")!=req["message_id"] or resp.get("src")!=name or resp.get("dst")!=node):
            raise ValueError(f"respuesta poll inválida de {name}")
        epoch=resp.get("epoch")
        if isinstance(epoch,bool) or not isinstance(epoch,(int,float)) or not math.isfinite(epoch): raise ValueError(f"timestamp inválido de {name}")
        raw.append((float(epoch),(t1-t0)/1e9,t1))
    reference=time.monotonic_ns()
    readings=[normalize(epoch,rtt,(reference-response_mono)/1e9) for epoch,rtt,response_mono in raw]
    return readings,[rtt for _,rtt,_ in raw]

def coordinator(node,cfg,port,run_id,apply,verify,local_epoch=None):
    names=cfg["order"]
    # Toda la ronda se valida antes de emitir ajustes: nodo faltante => no se aplica.
    before,rtts=sample_round(node,names,cfg,port,run_id,local_epoch=local_epoch)
    mean,deltas=calculate(before); spread_before=dispersion(before)
    print(json.dumps({"phase":"before","normalized_epoch":dict(zip(names,before)),"rtt_seconds":dict(zip(names,rtts),),"mean_epoch":mean,"deltas_seconds":dict(zip(names,deltas)),"dispersion_seconds":spread_before},indent=2))
    local_offset=0.0; confirmed=[]; failed=[]
    for name,delta in zip(names,deltas):
        try:
            if name==node:
                if apply: guarded_apply(node,time.time()+delta)
                else: local_offset+=delta
                confirmed.append(name); continue
            req=message("berkeley","adjustment",run_id,node,name,round_id=run_id,delta_seconds=delta)
            info=node_info(cfg,name); ack=tcp_exchange(info["host"],info.get("berkeley_port",port),req)
            if ack.get("algorithm")!="berkeley" or ack.get("type")!="adjustment_ack" or ack.get("message_id")!=req["message_id"] or ack.get("src")!=name or ack.get("round_id")!=run_id:
                raise ValueError("ACK de ajuste no correlacionado")
            if apply and ack.get("applied") is not True: raise RuntimeError("worker no confirmó aplicación física (--apply)")
            confirmed.append(name)
        except Exception as exc: failed.append({"node":name,"error":str(exc)})
    print(json.dumps({"phase":"adjustment","confirmed":confirmed,"failed":failed,"atomic":False}))
    if failed: raise RuntimeError("ajuste parcial o incompleto; revisar nodos confirmados/fallidos")
    result={"before":before,"deltas":deltas,"confirmed":confirmed,"failed":failed}
    if verify:
        after,verify_rtts=sample_round(node,names,cfg,port,run_id,local_offset,local_epoch)
        spread_after=dispersion(after)
        verification={"phase":"verification","normalized_epoch":dict(zip(names,after)),"rtt_seconds":dict(zip(names,verify_rtts)),"dispersion_before_seconds":spread_before,"dispersion_after_seconds":spread_after,"dispersion_reduced":spread_after<spread_before}
        print(json.dumps(verification,indent=2))
        logger=setup_log("berkeley",node,run_id)
        log_event(logger,run_id=run_id,message_id="verification",node=node,event="verification",dispersion_before_seconds=spread_before,dispersion_after_seconds=spread_after,normalized_after=dict(zip(names,after)))
        result.update({"after":after,"dispersion_before_seconds":spread_before,"dispersion_after_seconds":spread_after,"dispersion_reduced":spread_after<spread_before})
    return result

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="mode",required=True)
    for mode in ("worker","coordinator"):
        q=sub.add_parser(mode); q.add_argument("--node",required=True); q.add_argument("--config"); q.add_argument("--bind"); q.add_argument("--port",type=int); q.add_argument("--run-id",default="b01"); q.add_argument("--apply",action="store_true")
    sub.choices["coordinator"].add_argument("--verify",action="store_true")
    a=p.parse_args(); cfg=load_config(a.config) if a.config else load_config(); port=a.port or cfg["ports"]["berkeley"]
    if a.mode=="worker": worker(a.node,a.bind or node_info(cfg,a.node)["host"],port,a.run_id,a.apply)
    else: coordinator(a.node,cfg,port,a.run_id,a.apply,a.verify)
if __name__=="__main__": main()
