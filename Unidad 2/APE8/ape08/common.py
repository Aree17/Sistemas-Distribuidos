"""Protocolo y utilidades compartidas (sin cambios al reloj del sistema)."""
from __future__ import annotations
import datetime as dt
import json
import logging
import os
import socket
import subprocess
import time
import uuid
from pathlib import Path

MAX_FRAME = 65536
DEFAULT_CONFIG = Path(__file__).resolve().parent.parent / "config/nodes.json"

def load_config(path=DEFAULT_CONFIG):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("order") != [f"pc{i}" for i in range(1, 6)]:
        raise ValueError("orden de nodos debe ser pc1..pc5")
    return data

def node_info(config, name):
    try: return config["nodes"][name]
    except KeyError as exc: raise ValueError(f"nodo desconocido: {name}") from exc

def message(algorithm, kind, run_id, src, dst, **fields):
    return {"algorithm": algorithm, "type": kind, "run_id": run_id,
            "message_id": fields.pop("message_id", uuid.uuid4().hex),
            "src": src, "dst": dst, **fields}

def send_frame(sock, obj):
    raw = json.dumps(obj, separators=(",", ":")).encode() + b"\n"
    if len(raw) > MAX_FRAME: raise ValueError("frame excede tamaño máximo")
    sock.sendall(raw)

def recv_frame(sock):
    buf = bytearray()
    while True:
        # Leer hasta newline para no consumir accidentalmente el siguiente frame
        # cuando TCP agrupa varios mensajes en un único segmento.
        chunk = sock.recv(1)
        if not chunk: raise ConnectionError("socket cerrado antes del frame")
        buf.extend(chunk)
        if len(buf) > MAX_FRAME: raise ValueError("frame excede tamaño máximo")
        if chunk == b"\n":
            obj = json.loads(buf[:-1].decode("utf-8"))
            if not isinstance(obj, dict): raise ValueError("JSON debe ser objeto")
            return obj

def recv_datagram(sock):
    raw, addr = sock.recvfrom(8192)
    obj = json.loads(raw.decode("utf-8"))
    if not isinstance(obj, dict): raise ValueError("JSON debe ser objeto")
    return obj, addr

def setup_log(algorithm, node, run_id):
    directory = Path("logs") / algorithm / run_id
    directory.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(f"{algorithm}.{node}.{run_id}")
    logger.setLevel(logging.INFO); logger.propagate = False
    if not logger.handlers:
        handler = logging.FileHandler(directory / f"{node}.jsonl", encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(message)s")); logger.addHandler(handler)
    return logger

def log_event(logger, **fields):
    record = {"utc": dt.datetime.now(dt.timezone.utc).isoformat(), "epoch_ns": time.time_ns(),
              "monotonic_ns": time.monotonic_ns(), **fields}
    logger.info(json.dumps(record, separators=(",", ":"), sort_keys=True))

def guarded_apply(node, target_epoch):
    """Falla cerrado: solo VM identificada; nunca se invoca en pruebas unitarias."""
    if node not in {f"pc{i}" for i in range(1, 6)}: raise PermissionError("identidad inválida")
    virt = subprocess.run(["systemd-detect-virt", "--vm"], capture_output=True, text=True)
    if virt.returncode or not virt.stdout.strip() or virt.stdout.strip() == "none":
        raise PermissionError("--apply requiere una VM detectada")
    host = socket.gethostname().split(".")[0]
    marker = Path("/etc/ape08-lab-node")
    if host != node or not marker.exists() or marker.read_text().strip() != node:
        raise PermissionError("hostname o marcador no coincide con identidad")
    result = subprocess.run(["sudo", "-n", "date", "-u", "-s", f"@{target_epoch:.9f}"],
                            capture_output=True, text=True, timeout=10)
    if result.returncode: raise RuntimeError(f"date falló: {result.stderr.strip()}")
    return {"stdout": result.stdout.strip(), "epoch_ns_after": time.time_ns()}

def tcp_exchange(host, port, request, timeout=3):
    with socket.create_connection((host, port), timeout=timeout) as sock:
        sock.settimeout(timeout); send_frame(sock, request); return recv_frame(sock)

def control_listener(bind, port, listener_ready, start_event, stop_event):
    """Canal separado de coordinación: READY no consume eventos del algoritmo."""
    with socket.socket() as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((bind, port)); srv.listen(); srv.settimeout(.5)
        while not stop_event.is_set():
            try: conn, _ = srv.accept()
            except socket.timeout: continue
            with conn:
                conn.settimeout(2)
                try:
                    command = bytearray()
                    while len(command) < 32 and not command.endswith(b"\n"):
                        chunk = conn.recv(1)
                        if not chunk: break
                        command.extend(chunk)
                    command = command.decode("ascii").strip()
                    if command == "READY": conn.sendall(("READY\n" if listener_ready.is_set() else "WAIT\n").encode())
                    elif command == "START" and listener_ready.is_set():
                        start_event.set(); conn.sendall(b"STARTED\n")
                    else: conn.sendall(b"ERROR\n")
                except (OSError, UnicodeError): pass
