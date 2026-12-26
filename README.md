# Portafolio digital — Sistemas Distribuidos

Este repositorio reúne las prácticas, proyectos, código fuente y documentación de la asignatura **Sistemas Distribuidos**. Está organizado por unidades y cada actividad vive en su propia carpeta.

La idea de este README es que puedas **encontrar la práctica, instalar lo necesario y ejecutarla** aunque nunca hayas programado. Si una práctica tiene documentación propia más detallada, se enlaza en su sección.

> **Regla de oro:** cada práctica es independiente. Antes de ejecutar una, entra a su carpeta y lee su README o sus documentos. No ejecutes dos proyectos que usen el mismo puerto al mismo tiempo.

---

## Índice

- [Antes de empezar](#antes-de-empezar)
- [Mapa del repositorio](#mapa-del-repositorio)
- [Requisitos por tecnología](#requisitos-por-tecnología)
- [Unidad 1](#unidad-1)
  - [APE 1 — Análisis de arquitecturas](#ape-1--análisis-de-arquitecturas)
  - [APE 2 — Comunicación cliente-servidor con archivos](#ape-2--comunicación-cliente-servidor-con-archivos)
  - [APE 3 — Sincronización de procesos](#ape-3--sincronización-de-procesos)
  - [APE 4 — Gateway distribuido con agente de IA](#ape-4--gateway-distribuido-con-agente-de-ia)
  - [APE 5 — Mensajería MQTT, RabbitMQ y SQLite](#ape-5--mensajería-mqtt-rabbitmq-y-sqlite)
  - [APE 6 — Monitoreo de flota con MQTT, RabbitMQ y Spring Boot](#ape-6--monitoreo-de-flota-con-mqtt-rabbitmq-y-spring-boot)
- [Unidad 2](#unidad-2)
  - [APE 9 — Exclusión mutua distribuida](#ape-9--exclusión-mutua-distribuida)
  - [APE 10 — Algoritmo Bully](#ape-10--algoritmo-bully)
  - [APE 11 — Tolerancia a fallas bizantinas (BFT)](#ape-11--tolerancia-a-fallas-bizantinas-bft)
- [Problemas frecuentes](#problemas-frecuentes)
- [Cómo moverte por el repositorio](#cómo-moverte-por-el-repositorio)

---

## Antes de empezar

### 1. Descargar el repositorio

Si ya tienes la carpeta en tu computadora, salta al paso 2. Si no, instala [Git](https://git-scm.com/downloads) y ejecuta en una terminal:

```bash
git clone <URL_DE_ESTE_REPOSITORIO>
cd Sistemas-Distribuidos
```

También puedes descargar el repositorio como ZIP desde GitHub, descomprimirlo y abrir una terminal dentro de la carpeta `Sistemas-Distribuidos`.

### 2. Abrir una terminal en la carpeta correcta

- **Windows:** abre la carpeta en el Explorador, haz clic derecho dentro y elige **Abrir en Terminal** o **Abrir en PowerShell**.
- **Linux:** haz clic derecho dentro de la carpeta y elige **Abrir terminal**.
- **macOS:** haz clic derecho sobre la carpeta y elige **Servicios → Nueva terminal en la carpeta**.

También puedes abrir una terminal y usar `cd` para entrar a la carpeta. Como varias rutas tienen espacios, escríbelas entre comillas:

```bash
cd "Unidad 1/APE3/Estacionamiento"
```

### 3. Comprobar que las herramientas están instaladas

Abre una terminal y ejecuta:

```bash
git --version
java -version
javac -version
python --version
python3 --version
mvn -version
docker --version
docker compose version
```

No necesitas tener todo instalado para todas las prácticas. La siguiente tabla indica qué usa cada una.

---

## Mapa del repositorio

| Unidad | Práctica | Ruta | Contenido principal | Estado |
|---|---|---|---|---|
| 1 | APE 1 | [`Unidad 1/APE 1`](<Unidad 1/APE 1/>) | Guía en PDF, sin código | Solo documento |
| 1 | APE 2 | [`Unidad 1/APE2`](<Unidad 1/APE2/>) | Python, cliente y servidor con archivos de texto | Funcional |
| 1 | APE 3 — Estacionamiento | [`Unidad 1/APE3/Estacionamiento`](<Unidad 1/APE3/Estacionamiento/>) | Spring Boot + frontend web | Funcional |
| 1 | APE 3 — Producto-Consumidor | [`Unidad 1/APE3/Producto-Consumidor`](<Unidad 1/APE3/Producto-Consumidor/>) | Spring Boot + Docker | Funcional |
| 1 | APE 3 — Puente | [`Unidad 1/APE3/Puente`](<Unidad 1/APE3/Puente/>) | Spring Boot + frontend web | Funcional |
| 1 | APE 4 | [`Unidad 1/APE4`](<Unidad 1/APE4/>) | Python, sockets, workers e IA | Requiere configuración |
| 1 | APE 5 | [`Unidad 1/APE5`](<Unidad 1/APE5/>) | MQTT, RabbitMQ, SQLite, Docker | Versión previa con errores conocidos |
| 1 | APE 6 | [`Unidad 1/APE6`](<Unidad 1/APE6/>) | MQTT, RabbitMQ, Spring Boot, SQLite | Funcional con configuración |
| 2 | APE 9 — Exclusión mutua | [`Unidad 2/APE9`](<Unidad 2/APE9/>) | Python, procesos y mensajes | Funcional |
| 2 | APE 10 — Algoritmo Bully | [`Unidad 2/APE10`](<Unidad 2/APE10/>) | Java, algoritmo Bully | Funcional |
| 2 | APE 11 — Fallas bizantinas (BFT) | [`Unidad 2/APE11`](<Unidad 2/APE11/>) | Docker, Spring Boot, Java 21, PowerShell | Funcional |

### Estructura resumida

```text
Sistemas-Distribuidos/
├── README.md
├── Unidad 1/
│   ├── APE 1/                  → PDF de la guía
│   ├── APE2/                   → cliente y servidor comunicados por archivos
│   ├── APE3/
│   │   ├── Estacionamiento/    → semáforos, Spring Boot, puerto 8080
│   │   ├── Producto-Consumidor/→ fábrica, Spring Boot, puerto 8080
│   │   └── Puente/             → puente de una dirección, Spring Boot, puerto 8082
│   ├── APE4/                   → servidor central, gateway, workers, IA
│   ├── APE5/                   → MQTT + RabbitMQ + SQLite (versión previa)
│   └── APE6/                   → MQTT + RabbitMQ + Spring Boot + SQLite
└── Unidad 2/
    ├── APE9/                   → algoritmos de exclusión mutua en Python
    ├── APE10/                  → algoritmo Bully en Java
    └── APE11/                  → consenso con fallas bizantinas (Docker + Spring Boot)
```

---

## Requisitos por tecnología

| Tecnología | Se usa en | Versión recomendada | Cómo comprobarla |
|---|---|---|---|
| **Git** | Todo el repositorio | Cualquier versión reciente | `git --version` |
| **JDK** | APE3, APE6, APE10 | Java 17 o superior; APE6 recomienda 21 | `java -version` y `javac -version` |
| **Maven** | APE3 y APE6 | 3.9 o superior | `mvn -version` |
| **Python** | APE2, APE4, APE5, APE6, APE9 | 3.10 o superior | `python --version` o `python3 --version` |
| **Docker Desktop** | APE3 Producto-Consumidor, APE5, APE6, APE11 | Última estable | `docker --version` y `docker compose version` |
| **Navegador web** | Interfaces de APE3 y APE6 | Chrome, Firefox, Edge, etc. | Abrir una página |
| **PowerShell** | APE11 | Windows PowerShell 5.1 o PowerShell 7 | `$PSVersionTable.PSVersion` |

### Instalación de las herramientas principales

- **Git:** <https://git-scm.com/downloads>
- **JDK (Eclipse Temurin):** <https://adoptium.net/>
- **Maven:** <https://maven.apache.org/download.cgi>
- **Python:** <https://www.python.org/downloads/>
- **Docker Desktop:** <https://www.docker.com/products/docker-desktop/>

> En Windows, durante la instalación de Python marca la opción **“Add Python to PATH”**. En macOS y Linux, usa `python3` y `pip3` si `python` no existe.

### Crear un entorno virtual de Python (recomendado)

Para no mezclar librerías entre prácticas, crea un entorno virtual dentro de la carpeta de la práctica:

**Linux/macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install <librerías>
```

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install <librerías>
```

**Windows CMD:**

```bat
python -m venv .venv
.venv\Scripts\activate.bat
pip install <librerías>
```

Para salir del entorno virtual usa `deactivate`.

---

# Unidad 1

## APE 1 — Análisis de arquitecturas

- **Ruta:** [`Unidad 1/APE 1`](<Unidad 1/APE 1/>)
- **Archivo:** [`U1_Practica1.pdf`](<Unidad 1/APE 1/U1_Practica1.pdf>)

Esta actividad es una guía de análisis colaborativo sobre arquitecturas de sistemas distribuidos. **No contiene código ejecutable.** Solo abre el PDF con tu visor de PDF o con el navegador.

---

## APE 2 — Comunicación cliente-servidor con archivos

- **Ruta:** [`Unidad 1/APE2`](<Unidad 1/APE2/>)
- **Documentación:** [`README.md`](<Unidad 1/APE2/README.md>)
- **Informe:** [`U1_APE2_Informe.pdf`](<Unidad 1/APE2/U1_APE2_Informe.pdf>)
- **Tecnologías:** Python 3.8 o superior, sin dependencias externas.

**Qué hace:** un cliente y un servidor independientes se comunican por medio de dos archivos de texto. El servidor convierte cada mensaje a mayúsculas y el cliente muestra la respuesta. La instalación y ejecución en Linux están en el README de la práctica.

---

## APE 3 — Sincronización de procesos

La práctica 3 agrupa tres proyectos independientes. Los tres usan **Java 17+** y **Spring Boot**.

> **Importante:** `Estacionamiento` y `Producto-Consumidor` usan el puerto **8080**. No los ejecutes al mismo tiempo salvo que cambies el puerto de uno de ellos. `Puente` usa el puerto **8082** y sí puede convivir con los otros.

### 3.1 Estacionamiento — semáforo contador

- **Ruta:** [`Unidad 1/APE3/Estacionamiento`](<Unidad 1/APE3/Estacionamiento/>)
- **Documentación:** [`README.md`](<Unidad 1/APE3/Estacionamiento/README.md>)
- **Tecnologías:** Java 17, Spring Boot, HTML/CSS/JavaScript.
- **Puerto:** `8080`.

**Qué hace:** simula 10 vehículos que compiten por 4 espacios de estacionamiento. Un semáforo contador impide que haya más de 4 vehículos dentro a la vez.

**Requisitos:** JDK 17+ y Maven. Este proyecto no incluye `mvnw`, así que necesitas `mvn` instalado o abrirlo desde un IDE como IntelliJ IDEA.

**Ejecutar el backend:**

```bash
cd "Unidad 1/APE3/Estacionamiento"
mvn spring-boot:run
```

También puedes compilar y ejecutar el JAR:

```bash
mvn clean package
java -jar target/estacionamiento-1.0.0.jar
```

**Abrir la interfaz:** abre el archivo `src/frontend/index.html` con doble clic o con la extensión *Live Server* de VS Code. La interfaz consulta `http://localhost:8080/api/estacionamiento`.

Si abres la interfaz desde otra computadora, cambia en `src/frontend/app.js` la línea:

```javascript
const API = 'http://localhost:8080/api/estacionamiento';
```

por la IP del equipo donde corre Spring Boot, por ejemplo `http://192.168.1.50:8080/api/estacionamiento`.

**Endpoints útiles:**

```text
POST http://localhost:8080/api/estacionamiento/iniciar
GET  http://localhost:8080/api/estacionamiento/estado
POST http://localhost:8080/api/estacionamiento/limpiar
```

---

### 3.2 Producto-Consumidor — fábrica de ensamblaje

- **Ruta:** [`Unidad 1/APE3/Producto-Consumidor`](<Unidad 1/APE3/Producto-Consumidor/>)
- **Documentación:** [`README.md`](<Unidad 1/APE3/Producto-Consumidor/README.md>)
- **Documentación del proyecto:** [`constitution.md`](<Unidad 1/APE3/Producto-Consumidor/constitution.md>)
- **Tecnologías:** Java 17, Spring Boot, Docker, HTML/CSS/JavaScript.
- **Puerto:** `8080`.

**Qué hace:** simula una fábrica con un almacén de capacidad máxima 5. Los productores agregan piezas y los consumidores las retiran. Se usan `BlockingQueue` y semáforos para evitar que el almacén se desborde o que un consumidor retire piezas de un almacén vacío.

**Opción A — ejecutar con Maven:**

```bash
cd "Unidad 1/APE3/Producto-Consumidor"
mvn spring-boot:run
```

Luego abre en el navegador:

```text
http://localhost:8080
```

> La interfaz está dentro de `src/main/resources/static`, por lo que Spring la sirve directamente. **No abras `index.html` con doble clic**; usa la dirección `http://localhost:8080`.

**Opción B — ejecutar con Docker:**

```bash
cd "Unidad 1/APE3/Producto-Consumidor"
docker compose up --build
```

Para detenerlo:

```bash
docker compose down
```

**Endpoints útiles:**

```text
POST http://localhost:8080/api/fabrica/iniciar?productores=2&consumidores=2&piezas=10&retardo=1500
POST http://localhost:8080/api/fabrica/detener
POST http://localhost:8080/api/fabrica/velocidad?retardo=500
GET  http://localhost:8080/api/fabrica/estado
```

---

### 3.3 Puente — una sola dirección activa

- **Ruta:** [`Unidad 1/APE3/Puente`](<Unidad 1/APE3/Puente/>)
- **Documentación:** [`README.md`](<Unidad 1/APE3/Puente/README.md>)
- **Tecnologías:** Java 17, Spring Boot, HTML/CSS/JavaScript.
- **Puerto:** `8082`.

**Qué hace:** simula un puente de un solo carril. Pueden cruzar vehículos hacia el Norte o hacia el Sur, pero nunca en ambos sentidos a la vez. Incluye lógica anti-inanición para que una dirección no monopolice el puente.

**Ejecutar en Linux/macOS:**

```bash
cd "Unidad 1/APE3/Puente"
chmod +x mvnw
./mvnw spring-boot:run
```

**Ejecutar en Windows PowerShell:**

```powershell
cd "Unidad 1\APE3\Puente"
.\mvnw.cmd spring-boot:run
```

También funciona con Maven instalado:

```bash
mvn spring-boot:run
```

**Abrir la interfaz:** abre `src/frontend/index.html` en el navegador. La interfaz consulta `http://localhost:8082/api/puente`.

Si usas otra computadora, cambia en `src/frontend/app.js`:

```javascript
const API = 'http://localhost:8082/api/puente';
```

por la IP del servidor.

---

## APE 4 — Gateway distribuido con agente de IA

- **Ruta:** [`Unidad 1/APE4`](<Unidad 1/APE4/>)
- **Documentación:** [`README.md`](<Unidad 1/APE4/README.md>)
- **Tecnologías:** Python 3.10+, sockets TCP, multiprocessing, `requests`, `python-dotenv`.
- **Puertos:** workers en `7001` y `7002`; gateway alternativo en `6000`.

**Qué hace:** un servidor central genera pedidos, los valida y consulta a un agente de IA para decidir a qué worker enviarlos. La comunicación entre procesos se hace con colas internas y la comunicación remota con sockets TCP.

### Archivos

| Archivo | Función |
|---|---|
| `main.py` | Servidor central: genera pedidos, los procesa y los envía a los workers. |
| `worker.py` | Worker que escucha en un puerto y recibe pedidos. |
| `agente_ia.py` | Consulta a un modelo de IA compatible con OpenAI/Open WebUI. |
| `gateway.py` | Gateway alternativo que escucha en el puerto 6000 y reparte entre workers. |

### Requisitos

```bash
cd "Unidad 1/APE4"
python3 -m venv .venv
source .venv/bin/activate        # Linux/macOS
pip install requests python-dotenv
```

En Windows:

```powershell
cd "Unidad 1\APE4"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install requests python-dotenv
```

### Configurar el archivo `.env`

Crea un archivo llamado `.env` dentro de `Unidad 1/APE4`:

```env
# Para main.py + agente_ia.py (endpoint compatible con OpenAI/Open WebUI)
OLLAMA_API_URL=http://localhost:3000/api/chat/completions
OPEN_WEBUI_API_KEY=tu_clave_aqui
OLLAMA_MODEL=qwen3-coder:30b
```

> `gateway.py` usa otro formato de respuesta (el campo `response` de Ollama). Si vas a usar `gateway.py`, configura `OLLAMA_API_URL` con el endpoint de generación de Ollama, por ejemplo `http://localhost:11434/api/generate`. No uses los dos formatos a la vez sin revisar el script.

Si no tienes un servidor de IA disponible, el programa no se detiene: `main.py` usa un *fallback* y envía los pedidos al primer worker. `gateway.py` usa *round robin*.

### Configurar las direcciones de los workers

En `main.py`, revisa la lista `WORKERS`:

```python
WORKERS = [
    ("192.168.1.102", 7001),
    ("192.168.1.112", 7001)
]
```

Esas son direcciones de ejemplo de otra red. Cámbialas por las IP reales de tus computadoras. Si vas a probar todo en una sola máquina, usa:

```python
WORKERS = [
    ("127.0.0.1", 7001),
    ("127.0.0.1", 7002)
]
```

### Ejecutar en varias computadoras

En cada computadora worker:

```bash
cd "Unidad 1/APE4"
python3 worker.py 7001
```

En otra terminal del servidor central:

```bash
cd "Unidad 1/APE4"
python3 main.py
```

El servidor imprimirá los pedidos y el resultado del enrutamiento. Para detenerlo usa `Ctrl+C`.

### Ejecutar todo en una sola computadora

Abre tres terminales dentro de `Unidad 1/APE4`:

**Terminal 1 — worker 1:**

```bash
python3 worker.py 7001
```

**Terminal 2 — worker 2:**

```bash
python3 worker.py 7002
```

**Terminal 3 — servidor central:**

```bash
python3 main.py
```

Recuerda cambiar `WORKERS` en `main.py` para que apunte a `127.0.0.1:7001` y `127.0.0.1:7002`.

### Variante con `gateway.py`

`gateway.py` es una alternativa independiente. Escucha en el puerto `6000`, recibe un JSON y lo reenvía a `127.0.0.1:7001` o `127.0.0.1:7002`. Para probarlo:

```bash
python3 gateway.py
```

Y desde otra terminal envía un pedido de prueba:

```bash
python3 -c "import socket,json; s=socket.create_connection(('127.0.0.1',6000)); s.send(json.dumps({'id_pedido':1,'peticion':'prueba'}).encode()); s.close()"
```

---

## APE 5 — Mensajería MQTT, RabbitMQ y SQLite

- **Ruta:** [`Unidad 1/APE5`](<Unidad 1/APE5/>)
- **Documentación:** [`README.md`](<Unidad 1/APE5/README.md>)
- **Tecnologías:** Python 3.10+, MQTT (Mosquitto), RabbitMQ, SQLite, Docker.
- **Puertos:** MQTT `1883`, RabbitMQ `5672`, consola web de RabbitMQ `15672`.

**Qué hace:** simula sensores de vehículos que publican datos de GPS, temperatura y combustible por MQTT. Un suscriptor los guarda en SQLite. La intención de la práctica es tener también un puente MQTT → RabbitMQ.

> **Aviso importante sobre esta carpeta:** es una versión previa/incompleta. En la copia actual:
>
> - `sensor_simulador.py` usa la variable `LAPTOP_ORIGEN` sin definirla, por lo que puede fallar al conectar.
> - `puente_mqtt_rabbit.py` es una copia del simulador de sensores, no contiene lógica de RabbitMQ, y además tiene `if _name_ == "_main_"` en lugar de `if __name__ == "__main__":`.
>
> Para el flujo completo y documentado, usa **[APE 6](#ape-6--monitoreo-de-flota-con-mqtt-rabbitmq-y-spring-boot)**. Si solo quieres probar la parte de MQTT + SQLite de APE5, sigue estos pasos.

### 1. Levantar los brokers con Docker

```bash
cd "Unidad 1/APE5"
mkdir -p mosquitto/data
docker compose up -d
```

Comprueba que estén activos:

```bash
docker compose ps
```

La consola web de RabbitMQ queda en <http://localhost:15672> con usuario `guest` y contraseña `guest` (solo para pruebas locales).

### 2. Preparar Python

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux/macOS
pip install paho-mqtt
```

En Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install paho-mqtt
```

### 3. Ajustar el broker

En `sensor_simulador.py`, `suscriptor_sqlite.py` y `puente_mqtt_rabbit.py` cambia la IP del broker por `localhost` si todo corre en tu máquina, o por la IP del servidor si usas varias computadoras:

```python
BROKER = "localhost"
# o:
BROKER_HOST = "192.168.1.50"
```

### 4. Ejecutar el suscriptor

```bash
python3 suscriptor_sqlite.py
```

Esto crea `telemetria.db` y guarda los mensajes que lleguen.

### 5. Ejecutar el simulador de sensores

En otra terminal, con el mismo entorno virtual activado:

```bash
python3 sensor_simulador.py
```

Si aparece el error de `LAPTOP_ORIGEN`, agrega al inicio de `sensor_simulador.py`:

```python
LAPTOP_ORIGEN = "mi-laptop"
```

o sustituye esa variable por un texto fijo en los `print`.

### 6. Detener los brokers

```bash
docker compose stop
```

Para eliminar los contenedores:

```bash
docker compose down
```

---

## APE 6 — Monitoreo de flota con MQTT, RabbitMQ y Spring Boot

- **Ruta:** [`Unidad 1/APE6`](<Unidad 1/APE6/>)
- **Documentación completa:** [`README.md`](<Unidad 1/APE6/README.md>)
- **Documentación de revisión:** [`documentacion.md`](<Unidad 1/APE6/documentacion.md>), [`explicacion_practica.md`](<Unidad 1/APE6/explicacion_practica.md>)
- **Tecnologías:** Python 3.10+, MQTT, RabbitMQ, Spring Boot, SQLite, Docker.
- **Puertos:** MQTT `1883`, AMQP `5672`, consola RabbitMQ `15672`, API REST `8080`.

**Qué hace:** los sensores simulados publican datos de vehículos (`VH-001`, `VH-002`, `VH-003`) en topics MQTT. Un puente en Python reenvía los mensajes a RabbitMQ. Una aplicación Spring Boot consume GPS, genera alertas por temperatura alta o combustible bajo y las reenvía a una cola de notificaciones. También expone una API REST de ejemplo.

> El README de APE6 está escrito para **Windows con PowerShell**. Si usas Linux o macOS, los comandos equivalentes se indican abajo. La guía de APE6 contiene los pasos detallados de red, usuarios de RabbitMQ, firewall y comprobaciones.

### Orden de arranque

1. Brokers (Mosquitto y RabbitMQ).
2. Aplicación Spring Boot (`fleet-monitor`).
3. Puente MQTT → RabbitMQ.
4. Simulador de sensores.
5. Suscriptor SQLite (opcional).

### 1. Levantar los brokers

```bash
cd "Unidad 1/APE6"
mkdir -p mosquitto/data
docker compose up -d mosquitto rabbitmq
```

Comprobar:

```bash
docker compose ps
docker compose logs --tail 50 rabbitmq
docker compose exec rabbitmq rabbitmq-diagnostics -q ping
```

### 2. Crear el usuario de RabbitMQ

No uses `guest` para conexiones remotas. Crea un usuario de laboratorio:

```bash
docker compose exec rabbitmq rabbitmqctl add_user flota
docker compose exec rabbitmq rabbitmqctl set_user_tags flota administrator
docker compose exec rabbitmq rabbitmqctl set_permissions -p / flota ".*" ".*" ".*"
docker compose exec rabbitmq rabbitmqctl list_users
```

El primer comando te pedirá una contraseña. Guárdala, la necesitarás en Spring y en el puente.

### 3. Preparar Python

```bash
python3 -m venv .venv
source .venv/bin/activate        # Linux/macOS
pip install "paho-mqtt==2.2.0" pika
```

En Windows:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install "paho-mqtt==2.2.0" pika
```

### 4. Ajustar las direcciones

Si todo corre en tu máquina, deja `localhost` o `127.0.0.1`. Si usas varias computadoras, cambia:

| Archivo | Variable |
|---|---|
| `sensor_simulador.py` | `BROKER` |
| `mqtt_subscriber.py` | `BROKER` |
| `mqtt_rabbitmq_bridge.py` | `MQTT_BROKER` y `RABBITMQ_HOST` |
| `fleet-monitor/src/main/resources/application.properties` | `spring.rabbitmq.host` |

Ejemplo:

```python
BROKER = "192.168.1.50"
RABBITMQ_HOST = "192.168.1.50"
```

### 5. Configurar Spring Boot

En `fleet-monitor/src/main/resources/application.properties`, agrega las propiedades de RabbitMQ. Puedes usar variables de entorno para no escribir la contraseña en el archivo:

```properties
spring.application.name=fleet-monitor
spring.rabbitmq.host=${RABBITMQ_HOST:127.0.0.1}
spring.rabbitmq.port=5672
spring.rabbitmq.username=${RABBITMQ_USER}
spring.rabbitmq.password=${RABBITMQ_PASSWORD}
server.address=0.0.0.0
server.port=8080
```

Si no quieres usar variables de entorno, escribe directamente `spring.rabbitmq.username=flota` y `spring.rabbitmq.password=TU_CONTRASENA`, pero **no subas contraseñas al repositorio**.

### 6. Iniciar Spring Boot

**Linux/macOS:**

```bash
cd "Unidad 1/APE6/fleet-monitor"
export RABBITMQ_HOST=127.0.0.1
export RABBITMQ_USER=flota
export RABBITMQ_PASSWORD=tu_contrasena
mvn spring-boot:run
```

**Windows PowerShell:**

```powershell
cd "Unidad 1\APE6\fleet-monitor"
$env:RABBITMQ_HOST = '127.0.0.1'
$env:RABBITMQ_USER = 'flota'
$env:RABBITMQ_PASSWORD = 'tu_contrasena'
.\mvnw.cmd spring-boot:run
```

> En Linux/macOS el proyecto incluye `mvnw.txt`, que es el script de Unix renombrado. Puedes usar `mvn` instalado, o renombrarlo a `mvnw` y ejecutar `chmod +x mvnw && ./mvnw spring-boot:run`.

Cuando Spring esté iniciado, la API estará en:

```text
http://localhost:8080/api/fleet/status
http://localhost:8080/api/fleet/vehicle/VH-001/telemetria
```

> La API actual devuelve datos de ejemplo; no consulta la telemetría real de RabbitMQ ni de SQLite.

### 7. Iniciar el puente

En otra terminal, desde `Unidad 1/APE6`, con el entorno virtual activado:

**Linux/macOS:**

```bash
export RABBITMQ_USER=flota
export RABBITMQ_PASSWORD=tu_contrasena
python3 mqtt_rabbitmq_bridge.py
```

**Windows PowerShell:**

```powershell
$env:RABBITMQ_USER = 'flota'
$env:RABBITMQ_PASSWORD = 'tu_contrasena'
.\.venv\Scripts\python.exe .\mqtt_rabbitmq_bridge.py
```

### 8. Iniciar los sensores

En otra terminal:

```bash
python3 sensor_simulador.py
```

El simulador publica datos de `VH-001`, `VH-002` y `VH-003` cada 5 segundos aproximadamente.

### 9. Suscriptor SQLite opcional

En otra terminal:

```bash
python3 mqtt_subscriber.py
```

Crea `telemetria.db` en la carpeta donde se ejecuta. Es independiente de Spring y de la API.

### 10. Comprobar el flujo

- **MQTT:** si tienes `mosquitto_sub`, ejecuta:

  ```bash
  mosquitto_sub -h localhost -t 'flota/#' -v
  ```

- **RabbitMQ:** abre <http://localhost:15672>, inicia sesión con `flota` y revisa las colas:
  - `cola.gps.telemetria`
  - `cola.alertas.temperatura`
  - `cola.combustible.nivel`
  - `cola.notificaciones`

- **Spring:** revisa la consola; deben aparecer logs de GPS y, cuando se superen los umbrales, alertas.

### 11. Detener todo

Detén primero los scripts Python con `Ctrl+C` y luego los contenedores:

```bash
docker compose stop rabbitmq
docker compose stop mosquitto
```

Para más detalle (firewall, IP, usuarios, problemas frecuentes), consulta el [README de APE6](<Unidad 1/APE6/README.md>).

---

# Unidad 2

## APE 9 — Exclusión mutua distribuida

- **Ruta:** [`Unidad 2/APE9`](<Unidad 2/APE9/>)
- **Documentación:** [`README.md`](<Unidad 2/APE9/README.md>)
- **Archivo principal:** [`algoritmos_exclusion.py`](<Unidad 2/APE9/algoritmos_exclusion.py>)
- **Tecnologías:** Python 3.8 o superior, solo bibliotecas estándar.
- **Dependencias externas:** ninguna.

**Qué hace:** implementa y compara tres algoritmos de exclusión mutua distribuida:

1. Servidor centralizado.
2. Ricart y Agrawala.
3. Anillo de token.
4. Experimento de inanición.

### Ejecutar con menú interactivo

```bash
cd "Unidad 2/APE9"
python3 algoritmos_exclusion.py
```

Se muestra un menú con las opciones 1 a 5. Elige una y presiona `Enter`.

### Ejecutar directamente un algoritmo

```bash
python3 algoritmos_exclusion.py --algoritmo centralizado
python3 algoritmos_exclusion.py --algoritmo ricart
python3 algoritmos_exclusion.py --algoritmo anillo
python3 algoritmos_exclusion.py --algoritmo experimento
python3 algoritmos_exclusion.py --algoritmo todos --rapido
```

Opciones útiles:

```text
--nodos N          número de nodos
--repeticiones N   accesos por nodo
--semilla N        semilla aleatoria
--limite N         tiempo máximo en segundos
--rapido           reduce las esperas para probar rápido
```

En Windows usa `python` en lugar de `python3` si es necesario.

---

## APE 10 — Algoritmo Bully

- **Ruta:** [`Unidad 2/APE10`](<Unidad 2/APE10/>)
- **Documentación:** [`README.md`](<Unidad 2/APE10/README.md>)
- **Informe:** [`informe.md`](<Unidad 2/APE10/informe.md>)
- **Resultados:** [`resultados.txt`](<Unidad 2/APE10/resultados.txt>)
- **Tecnologías:** Java 17 o superior, sin dependencias externas.
- **Puertos:** no usa red ni puertos.

**Qué hace:** simula el algoritmo Bully con cinco procesos (`P1` a `P5`). `P5` es el coordinador inicial, falla, `P2` detecta la falla e inicia la elección. El nuevo coordinador es el proceso activo con el ID más alto (`P4`). El programa registra los mensajes `ELECTION`, `OK` y `COORDINATOR`, cuenta los mensajes y mide el tiempo de convergencia.

### Ejecutar en Linux/macOS

```bash
cd "Unidad 2/APE10"
chmod +x run.sh
./run.sh
```

### Ejecutar en Windows

```powershell
cd "Unidad 2\APE10"
New-Item -ItemType Directory -Force out
javac -encoding UTF-8 -d out *.java
java -cp out PracticaBully
```

### Ejecutar manualmente en cualquier sistema

```bash
cd "Unidad 2/APE10"
mkdir -p out
javac -encoding UTF-8 -d out *.java
java -cp out PracticaBully
```

El resultado esperado para el escenario de 5 procesos es:

```text
Nuevo coordinador: P4
Mensajes ELECTION: 6
Mensajes OK: 3
Mensajes COORDINATOR: 3
Mensajes totales: 12
Tiempo de convergencia: 54 ms (simulado)
```

---

## APE 11 — Tolerancia a fallas bizantinas (BFT)

- **Ruta:** [`Unidad 2/APE11`](<Unidad 2/APE11/>) (código en `proyecto/`, scripts en `proyecto/scripts/bft/`)
- **Documentación:** [`README.md`](<Unidad 2/APE11/README.md>) — instalación y demostración paso a paso en consola
- **Tecnologías:** Docker Desktop, Spring Boot, Java 21 (compilado dentro de Docker), PowerShell.
- **Puertos:** `8091`–`8094` con 4 nodos y `8091`–`8097` con 7 nodos.

**Qué hace:** simula consenso con nodos bizantinos sobre el clúster de coordinadores del proyecto "Sistema de Votación en Tiempo Real". Cada nodo es un contenedor que se comunica por HTTP; el coordinador se elige con Bully y decide cada ronda de votación SI/NO de la propuesta `Aprobar Transacción`. Los nodos bizantinos envían votos contradictorios (SI a unos nodos y NO a otros), el sistema los detecta comparando lo que recibió cada nodo y compara la mayoría simple con un modo reforzado que los excluye. Incluye escenarios con N=4 y N=7 nodos y 0, 1 o 2 bizantinos, verificando la condición `N ≥ 3f + 1`.

### Ejecutar la demostración (Windows, PowerShell)

Con Docker Desktop abierto:

```powershell
cd "Unidad 2\APE11\proyecto"
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\bft\run-bft.ps1 -N 4 -HonestPattern AllSI -RoundId DEMO-1 -StartCluster
.\scripts\bft\run-bft.ps1 -N 4 -ByzantineIds 1,2 -HonestPattern Split -RoundId DEMO-2
```

La primera ejecución tarda unos minutos porque construye la imagen. Para los 6 escenarios completos (N=4/7 con 0, 1 y 2 bizantinos):

```powershell
.\scripts\bft\run-bft-matrix.ps1
```

Para apagar solo los contenedores de esta práctica:

```powershell
docker compose -p ape11-bft --profile seven -f distributed/coordinator-cluster.yml -f ape11-network.yml down
```

En la salida, `EMITTER` muestra los votos que envía cada nodo, `equivocation=` los emisores contradictorios detectados y `SIMPLE`/`REINFORCED` las decisiones de cada modo (`APROBADA`, `RECHAZADA` o `SIN_CONSENSO`).

---

## Problemas frecuentes

| Síntoma | Qué revisar |
|---|---|
| `java: command not found` o `javac: command not found` | Instala un JDK 17+ y verifica `java -version` y `javac -version`. En Windows configura `JAVA_HOME` y el `PATH`. |
| `mvn: command not found` | Instala Maven o usa el wrapper `./mvnw` / `mvnw.cmd` si el proyecto lo incluye. |
| `python: command not found` | Prueba `python3`. En Windows reinstala Python marcando “Add Python to PATH”. |
| `ModuleNotFoundError: No module named ...` | Activa el entorno virtual e instala la librería con `pip install ...`. |
| `Permission denied` al ejecutar `./run.sh` o `./mvnw` | Ejecuta `chmod +x run.sh` o `chmod +x mvnw` antes de correrlo. |
| `Port 8080 was already in use` | Ya hay otro proyecto usando 8080. Detén el otro proceso o cambia el puerto. `Estacionamiento` y `Producto-Consumidor` usan el mismo puerto. |
| La interfaz web se ve vacía o da error | Verifica que el backend esté corriendo y que la URL `API` en `app.js` apunte al puerto correcto. |
| `Connection refused` en MQTT o RabbitMQ | El broker no está iniciado, la IP es incorrecta o el puerto no está publicado. Revisa `docker compose ps`. |
| RabbitMQ rechaza el usuario `guest` | Crea el usuario `flota` y usa sus credenciales, sobre todo si te conectas desde otra computadora. |
| Docker no responde | Abre Docker Desktop y espera a que el motor esté listo. Comprueba con `docker info`. |
| La ruta tiene espacios y el comando falla | Escribe la ruta entre comillas: `cd "Unidad 1/APE3/Estacionamiento"`. |
| `docker compose` no existe | Actualiza Docker Desktop; en versiones antiguas se usa `docker-compose` con guion. |

---

## Cómo moverte por el repositorio

1. Elige la unidad y la práctica en el [mapa del repositorio](#mapa-del-repositorio).
2. Entra a su carpeta con `cd "ruta/de/la/practica"`.
3. Lee el README o los documentos de esa práctica.
4. Instala solo las herramientas que esa práctica necesita.
5. Ejecuta los comandos en el orden indicado.
6. Guarda evidencias (capturas, salidas de terminal, resultados) si la práctica lo requiere.

### Orden sugerido para aprender

1. **APE 1:** entender los conceptos y arquitecturas.
2. **APE 2:** comunicar un cliente y un servidor desacoplados.
3. **APE 3:** practicar concurrencia, semáforos y exclusión mutua con Java.
4. **APE 9:** comparar algoritmos de exclusión mutua distribuida en Python.
5. **APE 10:** aplicar elección de coordinador con el algoritmo Bully.
6. **APE 4:** comunicar procesos con sockets y workers.
7. **APE 5 y APE 6:** integrar mensajería MQTT, RabbitMQ, Docker y Spring Boot.
8. **APE 11:** simular consenso con fallas bizantinas sobre un clúster de contenedores.

---

**Asignatura:** Sistemas Distribuidos  
**Ciclo:** Sexto  
**Repositorio:** Portafolio digital de prácticas
