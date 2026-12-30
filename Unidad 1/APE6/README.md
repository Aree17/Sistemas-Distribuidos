# APE 6 — Monitoreo de flota con MQTT, RabbitMQ y Spring Boot

[← Volver al portafolio](../../README.md)

## Descripción

Los sensores simulados publican GPS, temperatura y combustible por MQTT. Un puente en Python envía el GPS y las alertas a RabbitMQ, una aplicación Spring Boot los consume y expone una API REST; de forma independiente, un suscriptor puede guardar toda la telemetría en SQLite.

```text
sensor_simulador.py ──MQTT──► Mosquitto ──► mqtt_rabbitmq_bridge.py ──AMQP──► RabbitMQ ──► fleet-monitor (Spring Boot)
                                  │
                                  └──► mqtt_subscriber.py ──► telemetria.db (SQLite)
```

- `fleet-monitor` escucha las colas `cola.gps.telemetria`, `cola.alertas.temperatura` y `cola.combustible.nivel`.
- El GPS recibido se almacena en memoria y se consulta por la API REST. Las alertas recibidas incrementan el contador `activeAlerts` y se reenvían a `cola.notificaciones`, que registra su recepción en el log.
- El estado en memoria se reinicia cuando se reinicia la aplicación Spring Boot.

## Estructura

```text
APE6/
├── README.md
├── requirements.txt
├── docker-compose.yml
├── mosquitto/
│   └── config/mosquitto.conf
├── sensor_simulador.py
├── mqtt_rabbitmq_bridge.py
├── mqtt_subscriber.py
└── fleet-monitor/
    ├── mvnw.txt
    ├── mvnw.cmd
    ├── pom.xml
    └── src/
```

| Archivo | Función |
|---|---|
| `docker-compose.yml` | Inicia Mosquitto y RabbitMQ. |
| `mosquitto/config/mosquitto.conf` | Configuración del broker MQTT. |
| `sensor_simulador.py` | Publica cada 5 s los datos de `VH-001`, `VH-002` y `VH-003`. |
| `mqtt_rabbitmq_bridge.py` | Pasa los mensajes MQTT a las colas de RabbitMQ. |
| `mqtt_subscriber.py` | Guarda toda la telemetría en SQLite (componente opcional). |
| `fleet-monitor/` | Aplicación Spring Boot con consumidores, almacén en memoria y API REST. |

## Requisitos

- Docker Engine con Docker Compose v2.
- JDK 17 o superior. El proyecto incluye el lanzador Maven (`mvnw.txt` en Linux y `mvnw.cmd` en Windows).
- Python 3.10 o superior con `venv` y `pip`.
- Dependencias de Python: `paho-mqtt==2.2.0` y `pika==1.3.2` (incluidas en `requirements.txt`).
- Git.
- Puertos `1883`, `9001`, `5672`, `15672` y `8080` libres. La APE 5 usa los mismos brokers y puertos; ejecuta una de las dos prácticas a la vez.

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git openjdk-17-jdk python3 python3-venv python3-pip docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE6"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Cierra la sesión y vuelve a entrar después de `usermod` para aplicar el grupo `docker`. En cada terminal de Python activa el entorno con `source .venv/bin/activate`.

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id EclipseAdoptium.Temurin.21.JDK -e --source winget
winget install --id Python.Python.3.13 -e --source winget
winget install --id Docker.DockerDesktop -e --source winget
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 1\APE6"
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Abre Docker Desktop y espera hasta que muestre **Engine running**. En cada terminal de Python repite `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y `.\.venv\Scripts\Activate.ps1`.

## Ejecución en una sola computadora

Abre una terminal por componente en `Unidad 1/APE6` y respeta el orden. En Windows escribe `python` en lugar de `python3`.

### Paso 1 — Levantar los brokers

Linux Mint:

```bash
docker compose up -d
docker compose exec rabbitmq rabbitmq-diagnostics -q ping
```

Windows PowerShell:

```powershell
docker compose up -d
docker compose exec rabbitmq rabbitmq-diagnostics -q ping
```

El diagnóstico de RabbitMQ debe mostrar `Ping succeeded`. La consola web de RabbitMQ está en <http://localhost:15672> con usuario y contraseña `guest`.

### Paso 2 — Iniciar la aplicación Spring Boot

En una terminal nueva entra en `fleet-monitor`. En Linux crea el lanzador ejecutable a partir de `mvnw.txt`; en Windows usa `mvnw.cmd`.

Linux Mint:

```bash
cd fleet-monitor
cp mvnw.txt mvnw
chmod +x mvnw
./mvnw clean test
./mvnw spring-boot:run
```

Resultado esperado de las pruebas: `Tests run: 1, Failures: 0, Errors: 0, Skipped: 0` y `BUILD SUCCESS`. La primera ejecución descarga Maven y las dependencias.

Windows PowerShell:

```powershell
cd fleet-monitor
.\mvnw.cmd clean test
.\mvnw.cmd spring-boot:run
```

La API queda disponible en `http://localhost:8080`. Deja esta terminal en ejecución.

### Paso 3 — Ejecutar los scripts de Python

Cada script va en su propia terminal con el entorno virtual activo y desde la carpeta `Unidad 1/APE6`.

Linux Mint:

```bash
python3 mqtt_rabbitmq_bridge.py
```

```bash
python3 mqtt_subscriber.py
```

```bash
python3 sensor_simulador.py
```

Windows PowerShell:

```powershell
python mqtt_rabbitmq_bridge.py
```

```powershell
python mqtt_subscriber.py
```

```powershell
python sensor_simulador.py
```

El suscriptor SQLite es opcional si solo vas a consultar la API. El sensor publica los datos de los tres vehículos y repite cada 5 segundos.

## Verificación

Espera al menos 10 segundos desde que inicia el sensor y ejecuta las consultas.

Linux Mint:

```bash
curl http://localhost:8080/api/fleet/status
curl http://localhost:8080/api/fleet/vehicle/VH-001/telemetria
docker compose exec mosquitto mosquitto_sub -t "flota/#" -C 3 -v
```

Windows PowerShell:

```powershell
Invoke-RestMethod "http://localhost:8080/api/fleet/status"
Invoke-RestMethod "http://localhost:8080/api/fleet/vehicle/VH-001/telemetria"
docker compose exec mosquitto mosquitto_sub -t "flota/#" -C 3 -v
```

Resultados esperados:

- `GET /api/fleet/status` devuelve `totalVehicles` mayor que cero (hasta `3` cuando ya publicaron los tres vehículos), `activeAlerts` con la cantidad de alertas recibidas y `timestamp`.
- `GET /api/fleet/vehicle/VH-001/telemetria` devuelve un arreglo con los mensajes GPS en formato JSON recibidos para `VH-001`. El arreglo está vacío solo si todavía no llegó ningún mensaje de ese vehículo.
- `mosquitto_sub` muestra tres mensajes con topics de la flota y sus cargas JSON. Se detiene solo con `-C 3`.
- En la terminal de Spring Boot aparecen líneas `GPS recibido desde la red:` y, cuando corresponde, `ALERTA TEMPERATURA:`, `ALERTA COMBUSTIBLE:` y `Notificación de alerta:`.
- Si se inicia `mqtt_subscriber.py`, la base `telemetria.db` contiene las tablas `gps_data`, `temp_data` y `fuel_data` con registros. Se puede comprobar con:

Linux Mint:

```bash
python3 -c "import sqlite3; c=sqlite3.connect('telemetria.db'); [print(t, c.execute(f'select count(*) from {t}').fetchone()[0]) for t in ('gps_data','temp_data','fuel_data')]"
```

Windows PowerShell:

```powershell
python -c "import sqlite3; c=sqlite3.connect('telemetria.db'); [print(t, c.execute(f'select count(*) from {t}').fetchone()[0]) for t in ('gps_data','temp_data','fuel_data')]"
```

Hay alerta de temperatura cuando el valor supera `4` °C y alerta de combustible cuando el nivel es menor que `20` %. Como los valores son aleatorios, las alertas aparecen cuando el sensor genera una lectura fuera de esos límites.

## API REST de `fleet-monitor`

| Método | Ruta | Respuesta |
|---|---|---|
| `GET` | `/api/fleet/status` | `totalVehicles`, `activeAlerts` y `timestamp`. |
| `GET` | `/api/fleet/vehicle/{id}/telemetria` | Lista de mensajes GPS recibidos para el vehículo indicado. |

## Uso entre computadoras

En una instalación distribuida, una computadora actúa como servidor y ejecuta Mosquitto, RabbitMQ, Spring Boot, el puente y el suscriptor; las demás ejecutan los sensores.

1. En el servidor obten la dirección IPv4 de la interfaz de red:

Linux Mint:

```bash
hostname -I
```

Windows PowerShell:

```powershell
ipconfig
```

2. En cada computadora con sensores define la IP del servidor antes de ejecutar el script.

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

3. Variables de entorno disponibles en los scripts Python:

| Variable | Valor por defecto | Uso |
|---|---|---|
| `MQTT_HOST` | `localhost` | IP o nombre del broker MQTT. |
| `MQTT_PORT` | `1883` | Puerto MQTT. |
| `RABBITMQ_HOST` | `localhost` | IP o nombre de RabbitMQ para el puente. |
| `TELEMETRIA_DB` | `telemetria.db` | Ruta de la base SQLite del suscriptor. |

4. Si el puente o el suscriptor se ejecutan en otra computadora, RabbitMQ debe aceptar conexiones desde esa red; para Spring Boot en otra computadora se define `SPRING_RABBITMQ_HOST` con la IP del servidor. Permite el puerto `1883` en el firewall del servidor.

Linux Mint:

```bash
sudo ufw allow 1883/tcp
```

Windows PowerShell (como administrador):

```powershell
New-NetFirewallRule -DisplayName "APE6 MQTT" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 1883 -Profile Private
```

No publiques direcciones IP privadas en el repositorio. El broker MQTT de esta práctica acepta conexiones anónimas; usa esta configuración en una red local de confianza.

## Detención y limpieza

1. Pulsa `Ctrl+C` en las terminales de `sensor_simulador.py`, `mqtt_subscriber.py`, `mqtt_rabbitmq_bridge.py` y Spring Boot.
2. Detén los contenedores:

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
