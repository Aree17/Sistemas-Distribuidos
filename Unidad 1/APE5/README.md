# APE5 — Telemetría de flota vehicular con MQTT y SQLite

## Descripción

Simulación de una flota de vehículos que envía telemetría por **MQTT**:

- **Simuladores de sensores** publican cada 5 s, para `vehiculo_01`, `vehiculo_02` y `vehiculo_03`,
  datos de **GPS** (latitud, longitud, velocidad), **temperatura** y **nivel de combustible**.
- Un **broker Mosquitto** (en Docker) distribuye los mensajes.
- Un **suscriptor** guarda cada lectura en una base **SQLite** (`telemetria.db`) y muestra **alertas**
  cuando la temperatura supera 4 °C o el combustible baja de 20 %.

El `docker-compose.yml` también levanta **RabbitMQ** (con consola web), pero ninguno de los scripts
actuales lo utiliza.

## Estructura

| Archivo | Función |
|---|---|
| `docker-compose.yml` | Broker Mosquitto (1883, 9001) y RabbitMQ (5672, consola 15672). |
| `mosquitto/config/mosquitto.conf` | Listener 1883, acceso anónimo y persistencia. |
| `sensor_simulador.py` | Simulador de sensores; topics `flota/<vehiculo>/<sensor>`. |
| `puente_mqtt_rabbit.py` | Segundo simulador (laptop `Valverde`); topics `flota/Valverde/<vehiculo>/<sensor>`. Pese al nombre, solo publica en MQTT. |
| `suscriptor_sqlite.py` | Se suscribe a `flota/+/gps`, `flota/+/temperatura`, `flota/+/combustible` y guarda en SQLite. |

Tablas de `telemetria.db`: `gps_data`, `temp_data` y `fuel_data`.

## Requisitos

- Docker Desktop con Docker Compose (computadora servidor).
- Python 3.8+ en cada computadora que ejecute scripts, con:

```powershell
pip install "paho-mqtt>=2.0"
```

- Puerto **1883** accesible desde las otras computadoras (firewall).

## Ejecución

### Paso 1 — Levantar el broker (computadora servidor)

Desde `Unidad 1/APE5`:

```powershell
docker compose up -d
docker compose ps
```

Consola de RabbitMQ (opcional): http://localhost:15672 (usuario y contraseña `guest`).

### Paso 2 — Iniciar el suscriptor (computadora servidor)

```powershell
python suscriptor_sqlite.py
```

Salida esperada: `Base de datos inicializada.`, `Suscripción exitosa a los topics de la flota.`

### Paso 3 — Configurar y ejecutar los simuladores

En cada computadora que simule vehículos, editar al inicio del script la IP del servidor:

```python
BROKER_HOST = "10.20.200.115"   # IP de la computadora con Mosquitto (ipconfig)
```

Si se ejecuta en la misma computadora del broker, usar `"localhost"`.

**`sensor_simulador.py`** — antes de ejecutarlo, definir la etiqueta del equipo (la variable se usa en el
script pero no está declarada, y sin ella termina con `NameError`). Añadir debajo de `PUERTO = 1883`:

```python
LAPTOP_ORIGEN = "Laptop1"
```

y ejecutar:

```powershell
python sensor_simulador.py
```

**`puente_mqtt_rabbit.py`** — ya define `LAPTOP_ORIGEN = "Valverde"`; ajustar `BROKER_HOST` y ejecutar:

```powershell
python puente_mqtt_rabbit.py
```

Cada simulador imprime `3 mensajes publicados ... para vehiculo_0X` cada 5 s.

> Los mensajes de `puente_mqtt_rabbit.py` usan topics de 4 niveles (`flota/Valverde/vehiculo_01/gps`),
> que **no** coinciden con las suscripciones `flota/+/gps` del suscriptor; por eso no se guardan en SQLite.
> Para almacenarlos, cambiar las suscripciones a `flota/#` o a `flota/+/+/gps`, etc.

### Paso 4 — Verificar los datos

En el suscriptor aparecen las alertas de temperatura y combustible. Para consultar la base:

```powershell
python -c "import sqlite3; c=sqlite3.connect('telemetria.db'); [print(t, c.execute(f'select count(*) from {t}').fetchone()[0]) for t in ('gps_data','temp_data','fuel_data')]"
```

Para ver los mensajes MQTT en vivo (desde el contenedor del broker):

```powershell
docker exec -it mosquitto_broker mosquitto_sub -t "flota/#" -v
```

### Detener

`Ctrl + C` en cada script y, en el servidor:

```powershell
docker compose down
```
