#!/usr/bin/env python3
"""Arranque SSH coordinado, recopilación y validación de Lamport/vectores."""
import argparse, concurrent.futures, json, os, shlex, socket, subprocess, sys, time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
def ssh_base(key): return ["ssh","-i",key,"-o","BatchMode=yes","-o","ConnectTimeout=4","-o","StrictHostKeyChecking=yes"]
def run_remote(key,host,command,timeout=6):
    return subprocess.run(ssh_base(key)+[f"lab@{host}",command],capture_output=True,text=True,timeout=timeout)
def control(key,host,port,command):
    py="import socket,sys;s=socket.create_connection((sys.argv[3],int(sys.argv[1])),2);s.sendall((sys.argv[2]+'\\n').encode());print(s.recv(64).decode().strip());s.close()"
    return run_remote(key,host,"python3 -c "+shlex.quote(py)+f" {port} {command} {shlex.quote(host)}")
def main():
    p=argparse.ArgumentParser(); p.add_argument("algorithm",choices=["lamport","vector"]); p.add_argument("run_id"); p.add_argument("duration",nargs="?",type=float,default=30); p.add_argument("--config",default=str(ROOT/"config/nodes.json")); p.add_argument("--key",default=os.environ.get("APE08_SSH_KEY",str(Path.home()/".ssh/ape08_ed25519"))); p.add_argument("--ready-timeout",type=float,default=45); a=p.parse_args()
    cfg=json.loads(Path(a.config).read_text()); nodes=cfg["order"]; app_port=cfg["ports"][a.algorithm]; ready_port=app_port+1000
    dest=ROOT/"logs"/a.algorithm/a.run_id
    if dest.exists(): p.error(f"ya existe {dest}; use RUN_ID nuevo")
    dest.mkdir(parents=True); processes={}
    module="ape08.lamport" if a.algorithm=="lamport" else "ape08.vector"
    for node in nodes:
        host=cfg["nodes"][node]["host"]; console=(dest/f"{node}.console.log").open("w",encoding="utf-8")
        args=f"python3 -u -m {module} node --node {node} --scenario {'all' if a.algorithm=='lamport' else 'concurrency'} --run-id {shlex.quote(a.run_id)} --duration {a.duration} --wait-for-start --start-timeout {a.ready_timeout} --ready-port {ready_port}"
        cmd=f"cd ~/ape08 && exec {args}"
        processes[node]=[subprocess.Popen(ssh_base(a.key)+[f"lab@{host}",cmd],stdout=console,stderr=subprocess.STDOUT),console]
    deadline=time.monotonic()+a.ready_timeout; pending=set(nodes); errors=[]
    while pending and time.monotonic()<deadline:
        for node in tuple(pending):
            host=cfg["nodes"][node]["host"]
            try:
                r=control(a.key,host,ready_port,"READY")
                if r.returncode==0 and "READY" in r.stdout: pending.remove(node)
                elif processes[node][0].poll() is not None: errors.append(f"{node} terminó antes de listener: {r.stderr.strip()}"); pending.remove(node)
            except (subprocess.TimeoutExpired,OSError): pass
        if pending: time.sleep(.4)
    if pending: errors.append("timeout; listeners no listos: "+", ".join(sorted(pending)))
    if not errors:
        def release(node): return control(a.key,cfg["nodes"][node]["host"],ready_port,"START")
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
            for node,r in zip(nodes,pool.map(release,nodes)):
                if r.returncode or "STARTED" not in r.stdout: errors.append(f"{node} no confirmó START: {r.stderr.strip()} {r.stdout.strip()}")
    deadline=time.monotonic()+a.duration+a.ready_timeout+10
    for node,(proc,console) in processes.items():
        remaining=max(0,deadline-time.monotonic())
        try: code=proc.wait(timeout=remaining)
        except subprocess.TimeoutExpired: proc.terminate(); errors.append(f"timeout esperando proceso {node}"); code=None
        console.close()
        if code not in (0,None): errors.append(f"proceso {node} salió con código {code}")
    if not errors:
        for node in nodes:
            host=cfg["nodes"][node]["host"]; remote=f"~/ape08/logs/{a.algorithm}/{shlex.quote(a.run_id)}/{node}.jsonl"
            r=subprocess.run(["scp","-i",a.key,"-o","BatchMode=yes","-o","StrictHostKeyChecking=yes",f"lab@{host}:{remote}",str(dest/f"{node}.jsonl")],capture_output=True,text=True,timeout=10)
            if r.returncode: errors.append(f"no se recopiló log {node}: {r.stderr.strip()}")
    if not errors:
        records=[]
        for node in nodes:
            path=dest/f"{node}.jsonl"
            if not path.exists(): errors.append(f"falta log {node}"); continue
            records.extend(json.loads(line) for line in path.read_text().splitlines() if line.strip())
        if a.algorithm=="lamport":
            sends={r["message_id"]:r for r in records if r.get("event")=="send"}; receives={r["message_id"]:r for r in records if r.get("event")=="receive"}
            if len(sends)!=15 or len(receives)!=15 or set(sends)!=set(receives): errors.append(f"incompleto: sends={len(sends)} receives={len(receives)} correlacionados={len(set(sends)&set(receives))}")
            for mid,r in receives.items():
                if r.get("clock_after",0)<=r.get("received_time",0) or r.get("clock_after",0)<=r.get("clock_before",0): errors.append(f"violación Lamport en {mid}")
        else:
            send_nodes={r.get("node") for r in records if r.get("event")=="send"}; comps=[r for r in records if r.get("event")=="comparison"]
            if not {"pc1","pc2"}.issubset(send_nodes) or len(comps)!=1 or comps[0].get("relation")!="concurrent": errors.append("no quedó demostrada la concurrencia pc1/pc2 en pc3")
    if errors:
        print("INCOMPLETO",*errors,sep="\n- ",file=sys.stderr); return 1
    print(f"{a.algorithm} run={a.run_id}: listeners 5/5, inicio coordinado y verificación de completitud aprobados; logs en {dest}")
    return 0
if __name__=="__main__": raise SystemExit(main())
