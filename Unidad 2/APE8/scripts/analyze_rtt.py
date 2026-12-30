#!/usr/bin/env python3
"""Correlaciona RTTs observados y resume transporte x condición; no crea muestras."""
import argparse,csv,json,os,statistics
from collections import defaultdict

REQ={"request","time_request"}; RESP={"response","time_response"}
def summarize(rows):
    samples=defaultdict(list)
    for row in rows:
        for metric in ("rtt_capture_seconds","rtt_app_seconds"):
            value=row.get(metric)
            if value not in (None,""):
                samples[(row["transport"],row["condition"],metric)].append(float(value))
    summary=[]
    for (transport,condition,metric),values in sorted(samples.items()):
        summary.append({"transport":transport,"condition":condition,"metric":metric,"n":len(values),"min_seconds":min(values),"mean_seconds":statistics.mean(values),"median_seconds":statistics.median(values),"max_seconds":max(values)})
    return summary

def analyze(path,fmt,default_condition,app_log_path=None):
    pairs=defaultdict(dict)
    if fmt=="capture":
        with open(path,newline="",encoding="utf-8") as f:
            for r in csv.DictReader(f):
                kind=r.get("type","").lower()
                if kind not in REQ|RESP: continue # ACK nunca se trata como respuesta de aplicación
                mid=r.get("message_id"); run=r.get("run_id");
                if not mid or not run: raise ValueError("CSV captura requiere run_id y message_id")
                transport=(r.get("transport") or "unknown").lower(); condition=r.get("condition") or default_condition
                timestamp=float(r["frame_time_epoch"])
                side="request" if kind in REQ else "response"
                key=(run,mid)
                if side in pairs[key]: raise ValueError(f"frame duplicado {side}: {key}")
                pairs[key].update({side:timestamp,"transport":transport,"condition":condition})
    else:
        with open(path,encoding="utf-8") as f:
            for line_no,line in enumerate(f,1):
                if not line.strip(): continue
                d=json.loads(line);
                if d.get("event")!="sample": continue
                if not d.get("run_id") or not d.get("message_id"): raise ValueError(f"JSONL línea {line_no}: falta correlación")
                key=(d["run_id"],d["message_id"])
                pairs[key].update({"app":float(d["rtt_seconds"]),"transport":d.get("transport","unknown"),"condition":d.get("condition",default_condition)})
    if app_log_path:
        if fmt!="capture": raise ValueError("--app-logs solo se combina con --format capture")
        with open(app_log_path,encoding="utf-8") as f:
            for line_no,line in enumerate(f,1):
                if not line.strip(): continue
                d=json.loads(line)
                if d.get("event")!="sample": continue
                key=(d.get("run_id"),d.get("message_id"))
                if not all(key): raise ValueError(f"JSONL línea {line_no}: falta correlación")
                pairs[key]["app"]=float(d["rtt_seconds"])
                pairs[key].setdefault("transport",d.get("transport","unknown"));pairs[key].setdefault("condition",d.get("condition",default_condition))
    rows=[]
    for (run,mid),v in sorted(pairs.items()):
        capture=v["response"]-v["request"] if "request" in v and "response" in v else ""
        if capture!="" and capture<0: raise ValueError(f"timestamps capture fuera de orden: {run}/{mid}")
        app=v.get("app","")
        rows.append({"run_id":run,"message_id":mid,"transport":v.get("transport","unknown"),"condition":v.get("condition",default_condition),"rtt_capture_seconds":capture,"rtt_app_seconds":app,"difference_seconds":float(capture)-float(app) if capture!="" and app!="" else ""})
    return rows,summarize(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("input"); p.add_argument("--format",choices=["capture","logs"],required=True); p.add_argument("--app-logs",help="JSONL Cristian a correlacionar con la captura por run_id/message_id"); p.add_argument("--condition",choices=["normal","jitter"],default="normal",help="condición de la captura si el CSV no incluye condition"); p.add_argument("--output",default="results/rtt-samples.csv"); p.add_argument("--summary",default="results/rtt-summary.csv"); a=p.parse_args()
    rows,summary=analyze(a.input,a.format,a.condition,a.app_logs)
    os.makedirs(os.path.dirname(a.output) or ".",exist_ok=True); os.makedirs(os.path.dirname(a.summary) or ".",exist_ok=True)
    sample_fields=["run_id","message_id","transport","condition","rtt_capture_seconds","rtt_app_seconds","difference_seconds"]
    with open(a.output,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=sample_fields); w.writeheader(); w.writerows(rows)
    summary_fields=["transport","condition","metric","n","min_seconds","mean_seconds","median_seconds","max_seconds"]
    with open(a.summary,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=summary_fields); w.writeheader(); w.writerows(summary)
    for s in summary: print(f"{s['transport']} {s['condition']} {s['metric']} n={s['n']} min={s['min_seconds']:.6f}s mean={s['mean_seconds']:.6f}s median={s['median_seconds']:.6f}s max={s['max_seconds']:.6f}s")
    print(f"Exportadas {len(rows)} muestras observadas a {a.output}; resumen a {a.summary}")
if __name__=="__main__": main()
