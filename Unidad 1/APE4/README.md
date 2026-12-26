# APE 4 — Gateway distribuido con agente de IA

[← Volver al portafolio](../../README.md)

## En qué se basa la práctica

Sistema distribuido en Python que procesa una ráfaga de pedidos simultáneos:

1. Un **servidor central** (`main.py`) ejecuta tres procesos comunicados por colas IPC
   (`multiprocessing.Queue`):
   - **Productor:** genera 5 pedidos de prueba (con distinta carga y distancia).
   - **Procesador:** valida cada pedido y lo marca como `VALIDADO`.
   - **Gateway TCP:** consulta a un **agente de IA** y envía el pedido por socket al worker elegido.
2. El **agente de IA** (`agente_ia.py`) pide a un modelo de lenguaje (servido con Ollama a través de
   Open WebUI) que clasifique el pedido como **CRITICO** o **NORMAL**:
   CRITICO → worker de índice 0, NORMAL → worker de índice 1. Si la IA falla, se usa el worker 0.
3. Los **workers** (`worker.py`) son nodos remotos que escuchan por TCP y muestran los pedidos recibidos.

`gateway.py` es una variante independiente: un gateway TCP en el puerto 6000 que recibe datos de
clientes, consulta a Ollama y los reparte entre dos servidores locales (puertos 7001 y 7002), con
**Round Robin** como respaldo si la IA no responde.

## Estructura

| Archivo | Función |
|---|---|
| `main.py` | Servidor central: productor, procesador y gateway TCP (procesos + colas IPC). |
| `agente_ia.py` | Cliente del modelo de IA (API compatible con OpenAI de Open WebUI). |
| `worker.py` | Nodo trabajador TCP; puerto por argumento (por defecto 7001). |
| `gateway.py` | Gateway TCP alternativo con IA + Round Robin. |

## Requisitos

- Python 3.8 o superior en todas las computadoras.
- `requests` y `python-dotenv` en la computadora del servidor central o del gateway. Los workers solo usan la biblioteca estándar.
- Un servidor Open WebUI/Ollama es opcional: sin él, `main.py` envía todos los pedidos al worker 0 y `gateway.py` usa Round Robin.
- Para usar varias computadoras, deben estar en la misma red.

## Instalación

### Linux

En Debian o Ubuntu:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE4"
python3 -m venv .venv
source .venv/bin/activate
pip install requests python-dotenv
```

Activa el entorno con `source .venv/bin/activate` en cada terminal nueva.

### Windows

En PowerShell:

```powershell
winget install --id Python.Python.3.13 -e
winget install --id Git.Git -e
```

Cierra PowerShell, abre una ventana nueva y ejecuta:

```powershell
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE4"
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv/Scripts/Activate.ps1
pip install requests python-dotenv
```

En cada terminal nueva, repite las líneas de `Set-ExecutionPolicy` y `Activate.ps1`. El permiso solo dura mientras la ventana está abierta.

## Configuración

### 1. Variables de entorno de la IA

Crear un archivo `.env` en `Unidad 1/APE4/` (no se versiona) con:

```env
OLLAMA_API_URL=http://<servidor-open-webui>/api/chat/completions
OPEN_WEBUI_API_KEY=<tu-api-key>
OLLAMA_MODEL=qwen3-coder:30b
```

- `agente_ia.py` usa `OLLAMA_API_URL`, `OPEN_WEBUI_API_KEY` y `OLLAMA_MODEL`.
- `gateway.py` usa `OLLAMA_API_URL` (endpoint de generación de Ollama) y `OLLAMA_MODEL`.

### 2. Direcciones de los workers

De forma predeterminada, `main.py` envía los pedidos a dos workers en la misma computadora (puertos 7001 y 7002), por lo que no hay que cambiar nada para una prueba local.

Para usar varias computadoras:

1. En cada computadora que ejecute un worker, obtén su IP:

   - Linux: `hostname -I`
   - Windows: `ipconfig` (dirección IPv4)

   Si aparecen varias, usa la de la red Wi-Fi o Ethernet que comparten los equipos.

2. En la computadora principal, escribe esas IP en la lista `WORKERS` de `main.py`:

   ```python
   WORKERS = [
       ("IP_DEL_WORKER_0", 7001),  # Worker 0: pedidos críticos
       ("IP_DEL_WORKER_1", 7001),  # Worker 1: pedidos normales
   ]
   ```

3. Comprueba la conexión con `ping IP_DEL_WORKER_0`.
4. Si el firewall del worker bloquea el puerto, permítelo:
   - Linux: `sudo ufw allow 7001/tcp`
   - Windows, en PowerShell como administrador: `New-NetFirewallRule -DisplayName 'APE4 worker' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 7001 -Profile Private`

La lista debe tener al menos dos entradas. No subas al repositorio las IP de tus equipos.

## Ejecución

Los ejemplos usan `python3`, el comando de Linux; **en Windows, escribe `python`**. Todo se ejecuta con el entorno virtual activado, desde `Unidad 1/APE4`.

### Paso 1 — Iniciar los workers

**En una sola computadora**, abre dos terminales. En la primera:

```bash
python3 worker.py 7001
```

En la segunda:

```bash
python3 worker.py 7002
```

**En varias computadoras**, ejecuta `python3 worker.py 7001` en cada una.

Cada worker muestra: `Nodo trabajador activo y escuchando en el puerto 7001...`

### Paso 2 — Iniciar el servidor central

En la computadora principal, dentro de `Unidad 1/APE4`:

```bash
python3 main.py
```

Salida esperada:

- `[PRODUCTOR IPC] Pedido #N colocado en la cola interna.`
- `[PROCESADOR IPC] Validando pedido ID: N`
- `[GATEWAY] Consultando a la IA ...` y la respuesta breve del modelo (CRITICO/NORMAL)
- `[GATEWAY TCP] Paquete #N enrutado con éxito al Worker en <ip>:<puerto>`

En cada worker aparece el JSON del pedido recibido. Detener con `Ctrl + C`.

### Variante — gateway con Round Robin

En una misma computadora, en terminales separadas:

```bash
python3 worker.py 7001
python3 worker.py 7002
python3 gateway.py
```

Desde otra terminal, envía un pedido de prueba al puerto **6000**:

```bash
python3 -c "import socket,json; s=socket.create_connection(('127.0.0.1',6000)); s.send(json.dumps({'id_pedido':1,'peticion':'prueba'}).encode()); s.close()"
```

El gateway lo reenvía a 7001 o 7002.

## Problemas frecuentes

| Síntoma | Causa / solución |
|---|---|
| `[ERROR TCP] No se pudo conectar con el worker remoto` | El worker no está activo, la IP es incorrecta o el firewall bloquea el puerto 7001. |
| `[AGENTE IA] Error al conectar con Open WebUI` | Revisar `.env`, la URL y la API key. Los pedidos se envían igualmente al worker 0. |
| `ModuleNotFoundError: dotenv` | Ejecutar `pip install requests python-dotenv`. |
