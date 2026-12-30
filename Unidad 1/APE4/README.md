# APE 4 — Gateway distribuido con agente de IA

[← Volver al portafolio](../../README.md)

## Descripción

Sistema distribuido en Python que procesa una ráfaga de pedidos simultáneos mediante procesos IPC, consulta opcionalmente a un agente de IA y reparte los pedidos entre workers TCP.

- **`main.py`**: servidor central con tres procesos comunicados por `multiprocessing.Queue`:
  - **Productor:** genera 5 pedidos de prueba con carga y distancia.
  - **Procesador:** valida cada pedido y lo marca como `VALIDADO`.
  - **Gateway TCP:** consulta al agente de IA y envía el pedido por socket al worker elegido.
- **`agente_ia.py`**: consulta un modelo en Ollama a través de Open WebUI. Si la respuesta contiene `CRITICO`, el pedido va al worker de índice `0` (puerto `7001`); si contiene `NORMAL`, va al índice `1` (puerto `7002`). Si la consulta falla, `main.py` asigna el pedido al worker `0`.
- **`worker.py`**: nodo trabajador TCP que escucha en el puerto indicado e imprime los pedidos recibidos.
- **`gateway.py`**: variante independiente. Escucha en el puerto `6000`, consulta a Ollama en `OLLAMA_API_URL` y envía cada pedido al worker `7001` o `7002`. Si la IA no está disponible, reparte los pedidos en modalidad **round-robin**.

## Estructura

```text
APE4/
├── README.md
├── requirements.txt
├── .env.example
├── agente_ia.py
├── main.py
├── gateway.py
└── worker.py
```

## Requisitos

- Python 3.10 o superior con `venv` y `pip`.
- Dependencias de Python: `requests` y `python-dotenv` (incluidas en `requirements.txt`).
- Git.
- Opcional: Ollama con un modelo instalado y Open WebUI para clasificación con IA.
- Puertos locales `7001` y `7002` para los workers; el puerto `6000` para la variante `gateway.py`.

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE4"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Para cada terminal nueva de esta práctica activa el entorno con `source .venv/bin/activate`.

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id Python.Python.3.13 -e --source winget
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 1\APE4"
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

En cada terminal nueva repite `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y `.\.venv\Scripts\Activate.ps1`.

## Configuración opcional de IA

Los scripts funcionan sin archivo `.env`: si no hay un servicio de IA disponible, se aplica el respaldo descrito en la descripción.

Para conectar Ollama/Open WebUI:

Linux Mint:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Edita `.env` con tu editor y ajusta los valores:

| Variable | Uso | Ejemplo |
|---|---|---|
| `OPEN_WEBUI_URL` | Endpoint de chat completions para `agente_ia.py`. | `http://localhost:3000/api/chat/completions` |
| `OPEN_WEBUI_API_KEY` | Clave de acceso de Open WebUI. | Tu clave local |
| `OLLAMA_API_URL` | Endpoint de generación para `gateway.py`. | `http://localhost:11434/api/generate` |
| `OLLAMA_MODEL` | Modelo disponible en tu instalación. | `qwen3-coder:30b` |

No versiones el archivo `.env`; el repositorio solo conserva `.env.example`.

## Ejecución — servidor central con `main.py`

Abre tres terminales en `Unidad 1/APE4` y activa el entorno virtual en cada una.

### Linux Mint

Terminal 1 — worker crítico:

```bash
python3 worker.py 7001
```

Terminal 2 — worker normal:

```bash
python3 worker.py 7002
```

Terminal 3 — servidor central:

```bash
python3 main.py
```

### Windows PowerShell

Terminal 1:

```powershell
python worker.py 7001
```

Terminal 2:

```powershell
python worker.py 7002
```

Terminal 3:

```powershell
python main.py
```

### Verificación

1. La Terminal 1 muestra `[WORKER] Nodo trabajador activo y escuchando en el puerto 7001.` y la Terminal 2 muestra el mensaje equivalente para el puerto `7002`.
2. La Terminal 3 muestra los mensajes `SERVIDOR CENTRAL ACTIVO`, la validación de los 5 pedidos y el enrutamiento de cada uno.
3. Cada pedido aparece impreso en el worker que lo recibió. Con la IA configurada, los pedidos `CRITICO` se dirigen al worker `7001` y los `NORMAL` al `7002`. Sin IA, los 5 pedidos se envían al worker `7001` como respaldo.
4. Pulsa `Ctrl+C` en la Terminal 3 para finalizar el servidor central y en las Terminales 1 y 2 para cerrar los workers.

## Ejecución — variante `gateway.py`

La variante `gateway.py` usa los mismos workers. Deja los workers de las Terminales 1 y 2 en ejecución y abre dos terminales nuevas.

Linux Mint — Terminal 3, inicia el gateway:

```bash
python3 gateway.py
```

Windows PowerShell — Terminal 3:

```powershell
python gateway.py
```

Linux Mint — Terminal 4, envía un pedido JSON por TCP:

```bash
python3 -c 'import socket; s=socket.create_connection(("127.0.0.1",6000)); s.sendall(b"{\"id_pedido\":101,\"peticion\":\"Consulta de estado\",\"carga_nodo\":\"normal\"}"); s.close()'
```

Windows PowerShell — Terminal 4:

```powershell
$cliente = [System.Net.Sockets.TcpClient]::new("127.0.0.1", 6000)
$flujo = $cliente.GetStream()
$datos = [System.Text.Encoding]::UTF8.GetBytes('{"id_pedido":101,"peticion":"Consulta de estado","carga_nodo":"normal"}')
$flujo.Write($datos, 0, $datos.Length)
$cliente.Close()
```

### Verificación de `gateway.py`

1. La Terminal 3 muestra `[GATEWAY] activo y conectado al entorno seguro...` y la línea `[GATEWAY] Enviado a ('127.0.0.1', 7001)` o `7002` según la decisión de la IA.
2. Sin IA configurada, el primer pedido se envía al worker `7001`; si envías un segundo pedido, se envía al worker `7002` y alterna en los siguientes.
3. El worker correspondiente imprime el JSON recibido con `id_pedido: 101`.
4. Pulsa `Ctrl+C` en la Terminal 3 para detener el gateway y en las Terminales 1 y 2 para detener los workers.

## Uso entre computadoras

1. Sustituye `127.0.0.1` en la lista `WORKERS` de `main.py` o en `servidores` de `gateway.py` por la IP de cada computadora.
2. Ejecuta en cada equipo remoto el worker con el puerto acordado:

```bash
python3 worker.py 7001
```

3. Verifica desde la computadora del servidor que los puertos estén accesibles y permite las conexiones entrantes en el firewall de los equipos que ejecutan los workers:

Linux Mint:

```bash
sudo ufw allow 7001/tcp
sudo ufw allow 7002/tcp
```

Windows PowerShell (como administrador):

```powershell
New-NetFirewallRule -DisplayName "APE4 Workers TCP" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 7001,7002 -Profile Private
```

No publiques direcciones IP privadas ni claves en el repositorio.
