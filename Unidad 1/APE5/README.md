# APE 5 — Mensajería MQTT, RabbitMQ y SQLite

[← Volver al portafolio](../../README.md)

## Descripción

Simulación de una flota de vehículos que envía telemetría por **MQTT**:

- Dos simuladores publican cada 5 segundos, para `vehiculo_01`, `vehiculo_02` y `vehiculo_03`, datos de **GPS** (`lat`, `lng`, `speed`), **temperatura** (`temperature`, `unit`) y **combustible** (`fuel_level`, `unit`).
- Cada simulador etiqueta sus mensajes con su origen (`laptop_origen`: `Laptop1` o `Valverde`).
- Un broker **Mosquitto** en Docker distribuye los mensajes.
- Un suscriptor guarda cada lectura en la base **SQLite** `telemetria.db` y muestra alertas cuando la temperatura supera 4 °C o el combustible baja de 20 %.
- El `docker-compose.yml` también levanta **RabbitMQ** con su consola de administración para la práctica de mensajería.

Los topics tienen la forma `flota/<vehiculo>/<sensor>` y el suscriptor usa las suscripciones `flota/+/gps`, `flota/+/temperatura` y `flota/+/combustible`.

## Estructura

```text
APE5/
├── README.md
├── requirements.txt
├── docker-compose.yml
├── mosquitto/
│   └── config/mosquitto.conf
├── sensor_simulador.py
├── puente_mqtt_rabbit.py
└── suscriptor_sqlite.py
```

| Archivo | Función |
|---|---|
| `docker-compose.yml` | Mosquitto (1883, 9001) y RabbitMQ (5672, consola 15672). |
| `mosquitto/config/mosquitto.conf` | Listener 1883 con acceso anónimo y persistencia. |
| `sensor_simulador.py` | Simulador principal; origen `Laptop1`. |
| `puente_mqtt_rabbit.py` | Segundo simulador; origen `Valverde` y topics `flota/<vehiculo>/<sensor>`. |
| `suscriptor_sqlite.py` | Suscriptor MQTT que crea y llena `telemetria.db`. |

## Requisitos

- Docker Engine con Docker Compose v2.
- Python 3.10 o superior con `venv` y `pip`.
- Dependencia de Python: `paho-mqtt` 2.x (incluida en `requirements.txt`).
- Git.
- Puertos `1883`, `9001`, `5672` y `15672` libres. La APE 6 usa los mismos puertos; ejecuta una de las dos prácticas a la vez.

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE5"
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Cierra la sesión y vuelve a entrar después de `usermod` para aplicar el grupo `docker`. En cada terminal nueva activa el entorno con `source venv/bin/activate`.

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id Python.Python.3.13 -e --source winget
winget install --id Docker.DockerDesktop -e --source winget
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 1\APE5"
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Abre Docker Desktop y espera hasta que muestre **Engine running**. En cada terminal nueva repite `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y `.\venv\Scripts\Activate.ps1`.

## Ejecución en una sola computadora

Abre una terminal por script en `Unidad 1/APE5` y activa el entorno virtual en cada terminal de Python.

### Paso 1 — Levantar los brokers

Linux Mint:

```bash
docker compose up -d
docker compose ps
```

Windows PowerShell:

```powershell
docker compose up -d
docker compose ps
```

Deben aparecer los servicios `mosquitto` y `rabbitmq` en estado `running`. La consola web de RabbitMQ está en <http://localhost:15672> con usuario y contraseña `guest`.

### Paso 2 — Iniciar el suscriptor

Linux Mint:

```bash
python3 suscriptor_sqlite.py
```

Windows PowerShell:

```powershell
python suscriptor_sqlite.py
```

Salida esperada:

```text
Base de datos inicializada.
Suscriptor conectado al broker (rc=...)
Suscripción exitosa a los topics de la flota.
```

### Paso 3 — Ejecutar el simulador principal

En otra terminal con el entorno activo.

Linux Mint:

```bash
python3 sensor_simulador.py
```

Windows PowerShell:

```powershell
python sensor_simulador.py
```

El simulador publica los datos de cada vehículo y avanza al siguiente cada 5 segundos.

### Paso 4 — Ejecutar el segundo simulador

En otra terminal con el entorno activo.

Linux Mint:

```bash
python3 puente_mqtt_rabbit.py
```

Windows PowerShell:

```powershell
python puente_mqtt_rabbit.py
```

Este simulador publica en los mismos topics `flota/<vehiculo>/<sensor>` con `laptop_origen` igual a `Valverde`; el suscriptor guarda sus mensajes en la misma base SQLite.

### Paso 5 — Verificar los datos

Espera al menos 10 segundos desde el inicio de los simuladores y consulta los conteos de la base.

Linux Mint:

```bash
python3 -c "import sqlite3; c=sqlite3.connect('telemetria.db'); [print(t, c.execute(f'select count(*) from {t}').fetchone()[0]) for t in ('gps_data','temp_data','fuel_data')]"
```

Windows PowerShell:

```powershell
python -c "import sqlite3; c=sqlite3.connect('telemetria.db'); [print(t, c.execute(f'select count(*) from {t}').fetchone()[0]) for t in ('gps_data','temp_data','fuel_data')]"
```

Resultado esperado: los tres conteos son mayores que cero y aumentan mientras los simuladores siguen publicando.

Para observar los mensajes MQTT en directo abre otra terminal en `Unidad 1/APE5`:

Linux Mint:

```bash
docker compose exec mosquitto mosquitto_sub -t "flota/#" -v
```

Windows PowerShell:

```powershell
docker compose exec mosquitto mosquitto_sub -t "flota/#" -v
```

Se muestran líneas con topics como `flota/vehiculo_01/gps`, `flota/vehiculo_02/temperatura` y `flota/vehiculo_03/combustible`, con el JSON de cada lectura. Pulsa `Ctrl+C` para cerrar la suscripción de comprobación.

Cuando una lectura supera 4 °C o baja de 20 % de combustible, el suscriptor imprime una línea `ALERTA:` en su terminal.

## Uso entre computadoras

El broker y el suscriptor pueden ejecutarse en una computadora servidor; los simuladores pueden ejecutarse en otros equipos de la misma red local.

1. En el servidor, obten la dirección IPv4 de la interfaz Wi-Fi o Ethernet:

Linux Mint:

```bash
hostname -I
```

Windows PowerShell:

```powershell
ipconfig
```

2. En la computadora del simulador, define `MQTT_HOST` con la IP del servidor antes de iniciar el script.

Linux Mint:

```bash
export MQTT_HOST="IP_DEL_SERVIDOR"
python3 sensor_simulador.py
```

Windows PowerShell:

```powershell
$env:MQTT_HOST = "IP_DEL_SERVIDOR"
python sensor_simulador.py
```

3. Variables opcionales disponibles en los scripts:

| Variable | Valor por defecto | Uso |
|---|---|---|
| `MQTT_HOST` | `localhost` | IP o nombre del broker Mosquitto. |
| `MQTT_PORT` | `1883` | Puerto MQTT. |
| `LAPTOP_ORIGEN` | `Laptop1` o `Valverde` | Etiqueta de origen del simulador. |
| `TELEMETRIA_DB` | `telemetria.db` | Ruta de la base SQLite del suscriptor. |

4. Si el firewall del servidor bloquea la conexión, permite el puerto `1883` en la red privada.

Linux Mint:

```bash
sudo ufw allow 1883/tcp
```

Windows PowerShell (como administrador):

```powershell
New-NetFirewallRule -DisplayName "APE5 MQTT" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 1883 -Profile Private
```

No publiques direcciones IP privadas en el repositorio. Usa esta configuración en una red local de confianza.

## Detención y limpieza

1. Pulsa `Ctrl+C` en las terminales de `sensor_simulador.py`, `puente_mqtt_rabbit.py` y `suscriptor_sqlite.py`.
2. Detén los contenedores desde `Unidad 1/APE5`:

```bash
docker compose down
```

3. Para repetir la práctica con una base vacía elimina `telemetria.db`.

Linux Mint:

```bash
rm -f telemetria.db
```

Windows PowerShell:

```powershell
Remove-Item telemetria.db -ErrorAction SilentlyContinue
```
