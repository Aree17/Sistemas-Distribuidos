import json
import os
import sqlite3
import paho.mqtt.client as mqtt

BROKER = os.getenv("MQTT_HOST", "localhost")
PUERTO = int(os.getenv("MQTT_PORT", "1883"))
DB_NAME = os.getenv("TELEMETRIA_DB", "telemetria.db")

def inicializar_base_datos():
    conexion = sqlite3.connect(DB_NAME)
    cursor = conexion.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gps_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id TEXT,
            lat REAL,
            lng REAL,
            speed REAL,
            timestamp TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS temp_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id TEXT,
            temperature REAL,
            unit TEXT,
            timestamp TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS fuel_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id TEXT,
            fuel_level REAL,
            unit TEXT,
            timestamp TEXT
        )
    """)
    
    conexion.commit()
    conexion.close()
    print("Base de datos inicializada.")

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Suscriptor conectado al broker MQTT ({reason_code})")
    client.subscribe("flota/+/gps")
    client.subscribe("flota/+/temperatura")
    client.subscribe("flota/+/combustible")
    print("Suscripción exitosa a los topics de la flota.")

def al_recibir_mensaje(client, userdata, mensaje):
    topic = mensaje.topic
    try:
        payload = json.loads(mensaje.payload.decode())
    except json.JSONDecodeError:
        return

    conexion = sqlite3.connect(DB_NAME)
    cursor = conexion.cursor()

    if "/gps" in topic:
        cursor.execute("""
            INSERT INTO gps_data (vehicle_id, lat, lng, speed, timestamp)
            VALUES (?, ?, ?, ?, ?)
        """, (payload["vehicle_id"], payload["lat"], payload["lng"], payload["speed"], payload["timestamp"]))
        
    elif "/temperatura" in topic:
        temperatura = payload["temperature"]
        if temperatura > 4:
            print(f"ALERTA: {payload['vehicle_id']} temperatura alta -> {temperatura} °C")
        cursor.execute("""
            INSERT INTO temp_data (vehicle_id, temperature, unit, timestamp)
            VALUES (?, ?, ?, ?)
        """, (payload["vehicle_id"], temperatura, payload["unit"], payload["timestamp"]))
        
    elif "/combustible" in topic:
        fuel_level = payload["fuel_level"]
        if fuel_level < 20:
            print(f"ALERTA: {payload['vehicle_id']} combustible bajo -> {fuel_level} %")
        cursor.execute("""
            INSERT INTO fuel_data (vehicle_id, fuel_level, unit, timestamp)
            VALUES (?, ?, ?, ?)
        """, (payload["vehicle_id"], fuel_level, payload["unit"], payload["timestamp"]))

    conexion.commit()
    conexion.close()

def principal():
    inicializar_base_datos()
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    client.on_message = al_recibir_mensaje
    client.connect(BROKER, PUERTO)
    client.loop_forever()

if __name__ == "__main__":
    principal()
