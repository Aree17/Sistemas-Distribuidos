# APE 6 — Monitoreo de flota con MQTT, RabbitMQ y Spring Boot

[← Volver al portafolio](../../README.md)

## En qué se basa la práctica

Los sensores simulados publican GPS, temperatura y combustible por MQTT. Un puente en Python envía el GPS y las alertas a RabbitMQ, y una aplicación Spring Boot los consume. De forma independiente, un suscriptor puede guardar la telemetría en SQLite.

```text
sensor_simulador.py ──MQTT──► Mosquitto ──► mqtt_rabbitmq_bridge.py ──AMQP──► RabbitMQ ──► fleet-monitor (Spring Boot)
                                  │
                                  └──► mqtt_subscriber.py ──► telemetria.db (SQLite)
```

- **Explicación detallada:** [`explicacion_practica.md`](explicacion_practica.md)

## Estructura

| Archivo | Función |
|---|---|
| `docker-compose.yml` | Inicia Mosquitto y RabbitMQ. |
| `mosquitto/config/mosquitto.conf` | Configuración del broker MQTT. |
| `sensor_simulador.py` | Publica cada 5 s los datos de `VH-001`, `VH-002` y `VH-003`. |
| `mqtt_rabbitmq_bridge.py` | Pasa los mensajes de MQTT a RabbitMQ. |
| `mqtt_subscriber.py` | Guarda la telemetría en SQLite (opcional). |
| `fleet-monitor/` | Aplicación Spring Boot: consumidores y API REST. |

| Puerto | Uso |
|---|---|
| 1883 | MQTT |
| 5672 | RabbitMQ (AMQP) |
| 15672 | Consola web de RabbitMQ |
| 8080 | API REST |
| 9001 | Publicado por Docker, sin uso |

## Requisitos

- Docker con Docker Compose.
- JDK 17 o superior. No hace falta instalar Maven, porque el proyecto incluye su propio lanzador.
- Python 3.8 o superior, con `paho-mqtt` 2.2.0 y `pika`.
- Los puertos de la tabla libres. La APE 5 usa los mismos brokers, así que no se pueden ejecutar a la vez.

## Instalación

### Linux

Instala Docker con la [guía oficial de tu distribución](https://docs.docker.com/engine/install/). En Ubuntu también puedes usar:

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
```

Luego, en Debian o Ubuntu:

```bash
sudo apt install -y git openjdk-17-jdk python3 python3-venv
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE6"
python3 -m venv .venv
source .venv/bin/activate
pip install "paho-mqtt==2.2.0" pika
```

Si tu distribución no ofrece `openjdk-17-jdk`, instala `openjdk-21-jdk`.

### Windows

En PowerShell:

```powershell
winget install --id Docker.DockerDesktop -e
winget install --id EclipseAdoptium.Temurin.21.JDK -e
winget install --id Python.Python.3.13 -e
winget install --id Git.Git -e
```

Abre Docker Desktop y espera a que indique "Engine running". Cierra PowerShell, abre una ventana nueva y ejecuta:

```powershell
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE6"
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv/Scripts/Activate.ps1
pip install "paho-mqtt==2.2.0" pika
```

No hace falta cambiar direcciones ni credenciales para usar una sola computadora: el código se conecta a `localhost` con el usuario predeterminado `guest`.

## Ejecución

Abre una terminal por componente en `Unidad 1/APE6` y respeta el orden. En las terminales de Python, activa primero el entorno virtual:

- Linux: `source .venv/bin/activate`
- Windows: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` y después `.venv/Scripts/Activate.ps1`

### Paso 1: brokers

Linux:

```bash
sudo docker compose up -d
sudo docker compose exec rabbitmq rabbitmq-diagnostics -q ping
```

Windows:

```powershell
docker compose up -d
docker compose exec rabbitmq rabbitmq-diagnostics -q ping
```

Si el diagnóstico falla, espera unos segundos y repítelo.

### Paso 2: Spring Boot

La primera ejecución descarga Maven y las dependencias.

Linux:

```bash
cd fleet-monitor
cp mvnw.txt mvnw
chmod +x mvnw
./mvnw spring-boot:run
```

Windows:

```powershell
cd fleet-monitor
./mvnw.cmd spring-boot:run
```

### Paso 3: scripts de Python

Cada script va en su propia terminal. En Windows, escribe `python` en lugar de `python3`.

```bash
python3 mqtt_rabbitmq_bridge.py
```

```bash
python3 mqtt_subscriber.py
```

```bash
python3 sensor_simulador.py
```

El suscriptor (`mqtt_subscriber.py`) es opcional. Paho puede mostrar un aviso de obsolescencia sobre los callbacks, porque los scripts usan la versión 1 de esa API.

## Comprobación

Linux:

```bash
curl http://localhost:8080/api/fleet/status
curl http://localhost:8080/api/fleet/vehicle/VH-001/telemetria
sudo docker compose exec mosquitto mosquitto_sub -t 'flota/#' -v
```

Windows:

```powershell
Invoke-RestMethod http://localhost:8080/api/fleet/status
Invoke-RestMethod http://localhost:8080/api/fleet/vehicle/VH-001/telemetria
docker compose exec mosquitto mosquitto_sub -t 'flota/#' -v
```

- En la terminal de Spring Boot aparecen los mensajes GPS y las alertas.
- Hay alerta si la temperatura supera 4 °C o el combustible baja de 20 %. Los valores son aleatorios, así que no aparece en todas las rondas.
- La consola de RabbitMQ está en <http://localhost:15672>, con usuario y contraseña `guest`.

### Alcance actual

- La API responde con datos de ejemplo; no consulta la telemetría recibida.
- Spring Boot registra el GPS en la terminal, pero no lo guarda. Solo lo hace el suscriptor SQLite.
- `cola.notificaciones` recibe las alertas y no tiene consumidor, por lo que sus mensajes se acumulan.

## Usar varias computadoras

Mosquitto, RabbitMQ, Spring Boot y el puente se ejecutan en una computadora, que actúa como servidor. Las demás ejecutan los sensores.

1. En el servidor, obtén su IP:

   - Linux: `hostname -I`
   - Windows: `ipconfig` (dirección IPv4)

   Si aparecen varias, usa la de la red Wi-Fi o Ethernet que comparten los equipos.

2. En cada computadora con sensores, escribe esa IP en `sensor_simulador.py`:

   ```python
   BROKER = "IP_DEL_SERVIDOR"
   ```

   Haz lo mismo en `mqtt_subscriber.py` si el suscriptor se ejecuta en otra computadora.

3. Si el firewall del servidor bloquea MQTT, permite el puerto:

   - Linux: `sudo ufw allow 1883/tcp`
   - Windows, en PowerShell como administrador: `New-NetFirewallRule -DisplayName 'MQTT' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 1883 -Profile Private`

No subas al repositorio las IP de tus equipos. MQTT acepta conexiones sin contraseña, así que usa esta configuración solo en una red de confianza.

## Detener

Presiona `Ctrl+C` en sensores, suscriptor, puente y Spring Boot, en ese orden. Después ejecuta `docker compose down` (en Linux, con `sudo`).

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| Windows: Docker no responde | Abre Docker Desktop y espera a que indique "Engine running". |
| El puerto 1883 está ocupado | Detén el otro broker MQTT o los contenedores de la APE 5. |
| El nombre `mosquitto_broker` ya está en uso | Ejecuta `docker compose down` en la carpeta de la APE 5. |
| `Connection refused` en MQTT o RabbitMQ | Revisa `docker compose ps`; RabbitMQ tarda unos segundos en iniciar. |
| Tiempo de espera agotado desde otra computadora | Comprueba la IP, el firewall y que los equipos estén en la misma red. |
| `ModuleNotFoundError: pika` o `paho` | Activa el entorno virtual y repite el comando `pip install`. |
| Error de versión de Java | Comprueba `java -version`. Debe ser 17 o superior; si no, revisa `JAVA_HOME`. |
