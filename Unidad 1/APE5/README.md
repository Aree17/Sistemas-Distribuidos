[← Volver al portafolio](../../README.md)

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
| `puente_mqtt_rabbit.py` | Segundo simulador (laptop `Valverde`); topics `flota/Valverde/<vehiculo>/<sensor>`. Pese al nombre, solo publica en MQTT y requiere la corrección del paso 3. |
| `suscriptor_sqlite.py` | Se suscribe a `flota/+/gps`, `flota/+/temperatura`, `flota/+/combustible` y guarda en SQLite. |

Tablas de `telemetria.db`: `gps_data`, `temp_data` y `fuel_data`.

## Requisitos

- Docker con Docker Compose en la computadora servidor.
- Python 3.8 o superior y `paho-mqtt` 2.x en cada computadora que ejecute scripts.
- Puertos 1883, 5672, 9001 y 15672 libres en el servidor.

La APE 6 usa los mismos puertos y nombres de contenedor, así que no se pueden ejecutar a la vez.

## Instalación en Linux

Instala Docker con la [guía oficial de tu distribución](https://docs.docker.com/engine/install/). En Ubuntu también puedes usar:

```bash
sudo apt update
sudo apt install -y docker.io docker-compose-v2
```

Luego, en Debian o Ubuntu:

```bash
sudo apt install -y git python3 python3-venv
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE5"
python3 -m venv venv
source venv/bin/activate
pip install "paho-mqtt>=2.0"
```

Activa el entorno con `source venv/bin/activate` en cada terminal nueva.

## Ejecución

### Paso 1: levantar los brokers

```bash
sudo docker compose up -d
sudo docker compose ps
```

La consola de RabbitMQ queda en <http://localhost:15672>, con usuario y contraseña `guest`.

### Paso 2: iniciar el suscriptor

En la computadora servidor:

```bash
python3 suscriptor_sqlite.py
```

Salida esperada: `Base de datos inicializada.` y `Suscripción exitosa a los topics de la flota.`

### Paso 3: ajustar los simuladores

Los scripts necesitan estos cambios antes de ejecutarse. Hazlos una sola vez:

```bash
# Dirección del broker: usa localhost o la IP del servidor (se obtiene con ip a)
sed -i 's/^BROKER_HOST = .*/BROKER_HOST = "localhost"/' sensor_simulador.py puente_mqtt_rabbit.py

# Etiqueta del equipo, que falta en sensor_simulador.py
sed -i '/^PUERTO = 1883/a LAPTOP_ORIGEN = "Laptop1"' sensor_simulador.py

# Condición de arranque, mal escrita en puente_mqtt_rabbit.py
sed -i 's/^if _name_ == "_main_":/if __name__ == "__main__":/' puente_mqtt_rabbit.py
```

Sin los dos últimos cambios, ambos scripts terminan con `NameError`.

### Paso 4: ejecutar un simulador

```bash
python3 sensor_simulador.py
```

Imprime `3 mensajes publicados para vehiculo_01` y pasa a otro vehículo cada 5 segundos.

El segundo simulador se ejecuta con `python3 puente_mqtt_rabbit.py`. Publica en topics de cuatro niveles, como `flota/Valverde/vehiculo_01/gps`, que no coinciden con las suscripciones `flota/+/gps`. Por eso, el suscriptor no guarda esos mensajes.

### Paso 5: verificar los datos

```bash
python3 -c "import sqlite3; c=sqlite3.connect('telemetria.db'); [print(t, c.execute(f'select count(*) from {t}').fetchone()[0]) for t in ('gps_data','temp_data','fuel_data')]"
```

Para ver los mensajes MQTT en vivo:

```bash
sudo docker exec -it mosquitto_broker mosquitto_sub -t "flota/#" -v
```

### Detener

Presiona `Ctrl+C` en cada script y, en el servidor, ejecuta:

```bash
sudo docker compose down
```

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `NameError: name 'LAPTOP_ORIGEN' is not defined` | Aplica el segundo cambio del paso 3. |
| `NameError: name '_name_' is not defined` | Aplica el tercer cambio del paso 3. |
| `Connection refused` o tiempo de espera agotado | Comprueba `BROKER_HOST`, los contenedores y el firewall (`sudo ufw allow 1883/tcp`). |
| El nombre `mosquitto_broker` ya está en uso | Ejecuta `sudo docker compose down` en la carpeta de la APE 6. |
