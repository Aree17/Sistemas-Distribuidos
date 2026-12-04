# Explicación de la práctica 006 — Mensajería distribuida con RabbitMQ y MQTT (Parte 2)

## 1. Objetivo

La práctica implementa un sistema de monitoreo de flota en el que sensores simulados publican datos por MQTT, un puente los reenvía a RabbitMQ y un microservicio Spring Boot los consume para registrar telemetría, generar alertas y exponer una API REST.

El objetivo académico es relacionar:

- el modelo **publicación/suscripción** de MQTT;
- el modelo de **colas y consumidores** de RabbitMQ;
- la integración entre ambos mediante un puente;
- el procesamiento de mensajes en consumidores Spring Boot;
- la consulta de resultados mediante una API REST.

> Esta explicación se reconstruyó a partir de los archivos actuales. No afirma un orden histórico de construcción ni resultados que no se hayan observado.

---

## 2. Herramientas y tecnologías identificadas

| Tecnología | Uso en el proyecto | Evidencia |
|---|---|---|
| Python 3 | Simulador, suscriptor SQLite y puente MQTT-AMQP | `sensor_simulador.py`, `mqtt_subscriber.py`, `mqtt_rabbitmq_bridge.py` |
| `paho-mqtt` | Cliente MQTT en los tres scripts | `import paho.mqtt.client` |
| Mosquitto | Broker MQTT | Servicio nativo `mosquitto.exe` y `mosquitto/config/mosquitto.conf` |
| `pika` | Cliente AMQP del puente | `import pika` en `mqtt_rabbitmq_bridge.py` |
| RabbitMQ | Broker de mensajes AMQP | Servicio `rabbitmq` de `docker-compose.yml` |
| Spring Boot 4.1.2 | Microservicio consumidor y API | `fleet-monitor/pom.xml` |
| Spring AMQP | Consumidores y plantilla RabbitMQ | `spring-boot-starter-amqp`, `@RabbitListener`, `RabbitTemplate` |
| Spring Web MVC | API REST | `spring-boot-starter-webmvc`, `@RestController` |
| Spring Data JPA + H2 | Dependencias de persistencia | `pom.xml`; sin entidades ni repositorios en el código |
| Docker Compose | Definición de contenedores Mosquitto y RabbitMQ | `docker-compose.yml` |
| SQLite | Almacenamiento local del suscriptor Python | `sqlite3`, `telemetria.db` en `mqtt_subscriber.py` |
| Maven Wrapper | Compilación del proyecto Java | `.mvn/wrapper/maven-wrapper.properties`, `mvnw.cmd` |

No se identificó frontend ni framework de interfaz.

---

## 3. Topología real

### 3.1 Diseño declarado en el enunciado

El enunciado indica que una computadora actúa como servidor y que los equipos se conectan mediante su IP. Esa adaptación busca que los brokers y el microservicio estén centralizados, mientras los clientes ejecutan simuladores o el puente.

### 3.2 Topología que realmente expresan los archivos

| Equipo | Componentes que ejecutaría | Configuración de destino |
|---|---|---|
| Servidor | Mosquitto, RabbitMQ, microservicio Spring Boot | Mosquitto en `0.0.0.0:1883`; RabbitMQ en `5672` y `15672`; API en `8080` |
| Cliente de sensores | `sensor_simulador.py` | `localhost:1883` en el código; debería apuntar al servidor |
| Cliente del puente | `mqtt_rabbitmq_bridge.py` | `localhost:1883` y `localhost:5672` en el código; debería apuntar al servidor |
| Cliente de respaldo local | `mqtt_subscriber.py` | `localhost:1883` en el código; guarda SQLite local |
| Navegador | Consulta de API | `http://<IP_SERVIDOR>:8080` si el servicio está arriba |

**Hallazgo importante:** la adaptación por IP está descrita en el objetivo, pero **no está implementada en los archivos**. Los tres scripts usan `localhost` y `application.properties` no declara el host de RabbitMQ. Por tanto, tal como está la copia, los componentes solo funcionarían si todos se ejecutan en la misma computadora que los brokers.

### 3.3 Función de cada equipo

- **Servidor:** aloja los brokers y el microservicio. Es el punto central de la arquitectura.
- **Equipo de sensores:** ejecuta el simulador y publica telemetría. No necesita almacenar nada.
- **Equipo del puente:** traduce MQTT a AMQP. Puede ejecutarse en el servidor o en un cliente, pero necesita acceso a ambos brokers.
- **Equipo de observación:** puede ejecutar `mosquitto_sub` o consultar la API. No modifica el sistema.
- **Equipo con SQLite:** si se ejecuta `mqtt_subscriber.py`, guarda una copia local de la telemetría. Es un camino alternativo, no el almacenamiento oficial del microservicio.

---

## 4. Preparación identificada

### 4.1 Lo que el proyecto requiere

- JDK 17 o superior para Spring Boot 4.
- Maven o Maven Wrapper para compilar.
- Python 3 con `paho-mqtt` y `pika`.
- Mosquitto para MQTT.
- RabbitMQ para AMQP.
- Docker y Docker Compose si se usan los contenedores.
- Conectividad TCP desde los clientes hacia el servidor en `1883`, `5672`, `15672` y `8080`, según corresponda.

### 4.2 Lo que se encontró en esta computadora

| Requisito | Estado observado |
|---|---|
| JDK 17+ | `java` en PATH es 1.8.0_491; `javac` 21.0.9; `JAVA_HOME` vacío. |
| Maven | No instalado; el wrapper no tiene Maven descargado. |
| Python 3 | 3.13.13 por defecto; 3.14.4 disponible con `py`. |
| `paho-mqtt` | 2.2.0 en Python 3.13; ausente en Python 3.14. |
| `pika` | Ausente. |
| Mosquitto | Servicio nativo activo en `0.0.0.0:1883`. |
| RabbitMQ | No instalado/no activo; puertos 5672 y 15672 cerrados. |
| Docker | CLI 29.6.2 y Compose 5.3.1; daemon no disponible. |
| API | Puerto 8080 cerrado. |

### 4.3 Lo que falta o no está documentado

- IP real del servidor.
- Credenciales de RabbitMQ.
- Variables de entorno o archivo de configuración para hosts y puertos.
- Entorno virtual de Python o `requirements.txt`.
- Entidades JPA, repositorios y migraciones.
- Consumidor de `cola.notificaciones`.
- Frontend.
- README propio del APE6.

---

## 5. Configuración existente

### 5.1 Docker Compose

`docker-compose.yml` define dos servicios:

- `mosquitto`: imagen `eclipse-mosquitto:2.0`, puertos `1883` y `9001`, volúmenes `./mosquitto/config` y `./mosquitto/data`.
- `rabbitmq`: imagen `rabbitmq:3-management`, puertos `5672` y `15672`.

Observaciones:

- No hay variables de entorno ni credenciales.
- No hay volumen persistente para RabbitMQ.
- La carpeta `mosquitto/data` no existe en la copia.
- El puerto `9001` se publica, pero la configuración de Mosquitto no declara un listener WebSocket.
- La clave `version: '3.8'` es obsoleta para la versión de Compose observada.
- El Mosquitto nativo ya ocupa `1883`; levantar el contenedor produciría conflicto.

### 5.2 Configuración de Mosquitto

`mosquitto/config/mosquitto.conf`:

```text
listener 1883
allow_anonymous true
persistence true
persistence_location /mosquitto/data
```

Este archivo está pensado para el contenedor. El servicio nativo observado usa su propia configuración (`C:\Program Files\Mosquitto\mosquitto.conf`), que declara `listener 1883 0.0.0.0` y `allow_anonymous true`, sin la persistencia del archivo del proyecto. Por eso, el comportamiento real del broker activo no coincide exactamente con el archivo revisado.

### 5.3 Configuración de Spring

`fleet-monitor/src/main/resources/application.properties` solo contiene:

```text
spring.application.name=fleet-monitor
```

No define:

- `spring.rabbitmq.host`
- `spring.rabbitmq.port`
- usuario o contraseña
- datasource
- consola H2
- puerto del servidor

Por tanto, Spring AMQP usaría los valores por defecto (`localhost:5672`) y la API se expondría en el puerto por defecto (`8080`) si se inicia.

---

## 6. Simulación de sensores

### 6.1 Archivo y lógica

`sensor_simulador.py`:

- Define tres vehículos: `VH-001`, `VH-002`, `VH-003` (`sensor_simulador.py:9`).
- Se conecta a `localhost:1883` (`sensor_simulador.py:7-8`, `:43`).
- Genera coordenadas base de Quito: latitud `-2.1709`, longitud `-79.9224` (`:15-16`).
- Genera latitud y longitud con variación aleatoria de ±0.01 (`:17-18`).
- Genera velocidad entre 20 y 80 (`:19`).
- Genera temperatura entre -5 y 8 °C (`:27`).
- Genera combustible entre 10 y 100 % (`:34`).
- Publica cada 5 segundos (`:65`).

### 6.2 Topics MQTT

| Topic | Payload | Frecuencia |
|---|---|---|
| `flota/VH-001/gps` | `vehicle_id`, `timestamp`, `lat`, `lng`, `speed` | Cada 5 s |
| `flota/VH-001/temperatura` | `vehicle_id`, `timestamp`, `temperature`, `unit` | Cada 5 s |
| `flota/VH-001/combustible` | `vehicle_id`, `timestamp`, `fuel_level`, `unit` | Cada 5 s |
| `flota/VH-002/...` | Igual estructura | Cada 5 s |
| `flota/VH-003/...` | Igual estructura | Cada 5 s |

Ejemplo de payload GPS:

```json
{
  "vehicle_id": "VH-001",
  "timestamp": "2026-11-08T10:45:00",
  "lat": -2.168412,
  "lng": -79.917330,
  "speed": 52.7
}
```

El simulador no incluye `laptop_origen`, aunque `GpsConsumer` lo menciona en un comentario y `GpsMessage` declara `laptopOrigen`. Esa correspondencia está incompleta.

---

## 7. Suscripción MQTT y almacenamiento local

`mqtt_subscriber.py` es un consumidor MQTT independiente:

- Se conecta a `localhost:1883` (`:6-7`, `:89`).
- Se suscribe a `flota/+/gps`, `flota/+/temperatura` y `flota/+/combustible` (`:91-93`).
- Crea la base `telemetria.db` con tres tablas (`:9-46`):
  - `gps_data`: `vehicle_id`, `lat`, `lng`, `speed`, `timestamp`.
  - `temp_data`: `vehicle_id`, `temperature`, `unit`, `timestamp`.
  - `fuel_data`: `vehicle_id`, `fuel_level`, `unit`, `timestamp`.
- Inserta cada mensaje (`:58-80`).
- Imprime alertas locales si temperatura > 4 o combustible < 20 (`:66-67`, `:75-76`).

Este script **no envía nada a RabbitMQ** y **no alimenta la API Spring**. Es un camino paralelo de almacenamiento local.

---

## 8. Puente MQTT → RabbitMQ

### 8.1 Archivo y lógica

`mqtt_rabbitmq_bridge.py`:

- Se conecta a MQTT en `localhost:1883` (`:5-6`, `:69`).
- Se conecta a RabbitMQ en `localhost` con los parámetros por defecto de `pika` (`:7`, `:10`).
- Declara las colas `cola.gps.telemetria`, `cola.alertas.temperatura` y `cola.combustible.nivel` como durables (`:13-15`).
- Se suscribe a `flota/#` (`:70`).
- Procesa cada mensaje (`:20-61`):
  - Si el topic contiene `/gps`, publica en `cola.gps.telemetria`.
  - Si contiene `/temperatura` y `temperature > 4`, crea una alerta `TEMP_ALERT` y publica en `cola.alertas.temperatura`.
  - Si contiene `/combustible` y `fuel_level < 20`, crea una alerta `FUEL_LOW` y publica en `cola.combustible.nivel`.

### 8.2 Detalle clave: exchange utilizado

El puente publica con:

```python
canal.basic_publish(
    exchange="",
    routing_key="cola.gps.telemetria",
    ...
)
```

`exchange=""` es el **exchange por defecto** de RabbitMQ. Su comportamiento es entregar el mensaje a la cola cuyo nombre coincida exactamente con la `routing_key`. Por eso el puente funciona aunque no use `exchange.fleet`.

Consecuencia:

- Las colas declaradas en `RabbitMQConfig.java` son las mismas que usa el puente, así que los consumidores Spring pueden recibir los mensajes.
- El exchange `exchange.fleet` y los bindings `gps.routing`, `temp.alert` y `fuel.routing` **no participan** en el flujo actual.
- El diseño declara una topología directa, pero la implementación usa el exchange por defecto. Es una diferencia entre lo declarado y lo ejecutado.

### 8.3 Persistencia de mensajes

- El puente publica con `delivery_mode=2` (`:34`, `:47`, `:60`), lo que marca el mensaje como persistente.
- Las colas se declaran durables.
- Para que la persistencia sea efectiva, RabbitMQ también debe tener almacenamiento persistente. El `docker-compose.yml` no define volumen para RabbitMQ, por lo que un contenedor recreado perdería los mensajes.
- El Mosquitto activo no usa la configuración de persistencia del proyecto.

---

## 9. Exchange, colas y bindings en Spring

`RabbitMQConfig.java` declara:

| Elemento | Valor | Líneas |
|---|---|---|
| Exchange | `exchange.fleet`, tipo `DirectExchange` | `:15-18` |
| Cola GPS | `cola.gps.telemetria`, durable | `:20-23` |
| Cola temperatura | `cola.alertas.temperatura`, durable | `:25-28` |
| Cola combustible | `cola.combustible.nivel`, durable | `:30-33` |
| Cola notificaciones | `cola.notificaciones`, durable | `:35-38` |
| Binding GPS | `exchange.fleet` ← `gps.routing` | `:40-43` |
| Binding temperatura | `exchange.fleet` ← `temp.alert` | `:45-48` |
| Binding combustible | `exchange.fleet` ← `fuel.routing` | `:50-53` |

`DirectExchange` sin parámetros adicionales es durable y no autoeliminable. Las colas se crean con `new Queue(nombre, true)`, es decir, durables.

**Uso real:** como el puente usa `exchange=""`, los bindings declarados no se usan. Las colas sí se usan porque el exchange por defecto enruta por nombre de cola.

---

## 10. Consumidores Spring Boot

### 10.1 `GpsConsumer`

`GpsConsumer.java`:

- Es un `@Component`.
- Escucha `cola.gps.telemetria` con `@RabbitListener` (`:13-14`).
- Recibe el mensaje como `String`.
- Lo registra con `log.info("GPS recibido desde la red: {}", message)` (`:17`).
- El comentario de `:19` indica que “posteriormente” se agregará la lógica de almacenamiento.

**Estado real:** no hay almacenamiento. El consumidor solo imprime el JSON.

### 10.2 `AlertConsumer`

`AlertConsumer.java`:

- Es un `@Component`.
- Inyecta `RabbitTemplate` (`:15-17`).
- Escucha `cola.alertas.temperatura` (`:19-20`).
- Escucha `cola.combustible.nivel` (`:25-26`).
- En ambos casos registra una advertencia y reenvía el mensaje a `cola.notificaciones` con `rabbitTemplate.convertAndSend(...)` (`:22`, `:28`).

`convertAndSend(String routingKey, Object message)` usa el exchange por defecto; por eso la `routingKey` es el nombre de la cola `cola.notificaciones`.

**Estado real:** no hay consumidor de `cola.notificaciones`. Los mensajes reenviados se acumulan en esa cola.

### 10.3 `GpsMessage`

`GpsMessage.java` define:

- `laptopOrigen`
- `vehicleId`
- `timestamp`
- `lat`
- `lng`
- `speed`

No tiene anotaciones JPA (`@Entity`, `@Table`, `@Id`), no se usa en ningún consumidor y no se mapea desde el JSON. Es una clase de modelo sin integración.

---

## 11. Alertas y notificaciones

### 11.1 Generación

Las alertas se generan en el puente, no en Spring:

- Temperatura > 4 °C → `TEMP_ALERT`.
- Combustible < 20 % → `FUEL_LOW`.

El simulador produce valores que pueden superar esos umbrales, por lo que las alertas pueden aparecer durante la ejecución.

### 11.2 Flujo

```text
Sensor → MQTT flota/VH-xxx/temperatura
       → Puente (temperature > 4)
       → RabbitMQ cola.alertas.temperatura
       → AlertConsumer
       → RabbitMQ cola.notificaciones
       → (sin consumidor)
```

Para combustible:

```text
Sensor → MQTT flota/VH-xxx/combustible
       → Puente (fuel_level < 20)
       → RabbitMQ cola.combustible.nivel
       → AlertConsumer
       → RabbitMQ cola.notificaciones
       → (sin consumidor)
```

### 11.3 Observación

El diseño de alertas está implementado hasta el reenvío a notificaciones. La “notificación” final no existe como consumidor, correo, SMS, WebSocket ni interfaz. La cola actúa como buzón de salida sin procesar.

---

## 12. Almacenamiento

### 12.1 Spring Boot

- `pom.xml` incluye `spring-boot-starter-data-jpa` y `h2` en runtime.
- No hay entidades, repositorios, servicios de persistencia ni migraciones.
- No hay configuración de datasource.
- `GpsConsumer` no guarda.
- La API no consulta la base.

Por tanto, el almacenamiento en el microservicio **no está implementado**.

### 12.2 SQLite

`mqtt_subscriber.py` sí guarda en `telemetria.db`, pero:

- Es un proceso Python independiente.
- Se ejecuta en el equipo donde se lance.
- No comparte datos con Spring ni con la API.
- No se encontró `telemetria.db` en la copia revisada.

### 12.3 Conclusión sobre almacenamiento

Hay dos caminos posibles, pero ninguno está integrado de extremo a extremo con la API:

1. SQLite local del suscriptor Python.
2. H2/JPA declarado pero no usado en Spring.

---

## 13. API REST

`FleetController.java`:

- `@RestController` y `@RequestMapping("/api/fleet")` (`:7-8`).
- `GET /api/fleet/status` (`:11-18`):
  - Devuelve `totalVehicles=3`.
  - Devuelve `activeAlerts=2`.
  - Devuelve `timestamp=new Date()`.
- `GET /api/fleet/vehicle/{id}/telemetria` (`:20-25`):
  - Devuelve una lista con `"Datos de telemetria para " + id`.

Ambas respuestas son fijas. No leen RabbitMQ, SQLite ni H2. No se ejecutaron porque el servicio no estaba en ejecución.

---

## 14. Interfaz

No existe frontend. No hay archivos HTML, CSS, JavaScript, plantillas Thymeleaf ni recursos estáticos. La única forma de consulta prevista es la API REST.

---

## 15. Secuencia lógica de ejecución reconstruida

> Esta secuencia es una reconstrucción lógica, no un registro histórico. No se ejecutó completa en esta revisión.

1. **Preparar el servidor**
   - Iniciar Mosquitto.
   - Iniciar RabbitMQ.
   - Verificar puertos `1883`, `5672` y `15672`.

2. **Preparar el microservicio**
   - Configurar JDK 17+.
   - Compilar `fleet-monitor` con Maven.
   - Iniciar Spring Boot.
   - Verificar que las colas y el exchange se declaren en RabbitMQ.
   - Verificar que la API responda en `8080`.

3. **Preparar el puente**
   - Instalar `paho-mqtt` y `pika`.
   - Ajustar los hosts al servidor (en una copia, si no se modifica el original).
   - Ejecutar `mqtt_rabbitmq_bridge.py`.
   - Verificar que se suscriba a `flota/#` y que no falle la conexión a RabbitMQ.

4. **Iniciar los sensores**
   - Ejecutar `sensor_simulador.py`.
   - Observar publicaciones cada 5 segundos.

5. **Observar el flujo**
   - Ver mensajes MQTT con `mosquitto_sub`.
   - Ver mensajes en las colas de RabbitMQ.
   - Ver los logs de `GpsConsumer` y `AlertConsumer`.
   - Verificar si `cola.notificaciones` acumula mensajes.

6. **Consultar la API**
   - `GET /api/fleet/status`.
   - `GET /api/fleet/vehicle/VH-001/telemetria`.
   - Recordar que las respuestas son fijas.

7. **Almacenamiento opcional**
   - Ejecutar `mqtt_subscriber.py` en un equipo con Python.
   - Verificar `telemetria.db`.
   - Este paso no alimenta la API.

---

## 16. Relación con las actividades 5 a 8

| Actividad | Implementación | Qué se puede afirmar |
|---|---|---|
| 5. Exchange, colas, bindings | `RabbitMQConfig.java` declara `exchange.fleet`, cuatro colas durables y tres bindings. | Está declarado en código; no se verificó en RabbitMQ porque el broker no estaba activo. |
| 6. Procesamiento y almacenamiento de GPS | `GpsConsumer` recibe y registra; no guarda. `GpsMessage` no se usa. | El procesamiento es solo de log; el almacenamiento no está implementado. |
| 7. Alertas y notificaciones | `AlertConsumer` registra y reenvía a `cola.notificaciones`. | El reenvío está implementado; no hay consumidor final de notificaciones. |
| 8. API | `FleetController` expone dos rutas con datos fijos. | La API existe en código, pero no refleja telemetría real. |

---

## 17. Adaptaciones respecto de la guía

### 17.1 Lo que se pretendía

La guía propone una arquitectura de mensajería con RabbitMQ y MQTT. La adaptación del curso consiste en usar una computadora como servidor y conectar los equipos por su IP.

### 17.2 Lo que realmente se encontró

- No hay una IP de servidor en el código ni en la configuración.
- Los tres scripts usan `localhost`.
- Spring usa los valores por defecto de RabbitMQ (`localhost`).
- No hay variables de entorno ni perfiles.
- El puente usa el exchange por defecto en lugar de `exchange.fleet`.
- El almacenamiento y la API están incompletos.
- No hay frontend.

### 17.3 Explicación de la adaptación sin volver al diseño de la guía

La arquitectura existente se puede describir así:

- **Servidor central:** concentra Mosquitto, RabbitMQ y Spring Boot.
- **Clientes:** ejecutan el simulador y, opcionalmente, el puente o el suscriptor SQLite.
- **Comunicación:** MQTT para sensores; AMQP para el microservicio; HTTP para consultas.
- **Adaptación pendiente:** reemplazar `localhost` por la IP del servidor en los clientes. Esa modificación no se aplicó en esta revisión.

La adaptación no convierte al servidor en un router ni sustituye funciones de red. Solo centraliza servicios y requiere que los clientes tengan ruta TCP hacia los puertos correspondientes.

---

## 18. Pruebas y resultados

### 18.1 Observado en ejecución

| Prueba | Resultado |
|---|---|
| Servicio Mosquitto | Activo, escuchando en `0.0.0.0:1883`. |
| Conectividad MQTT local | `127.0.0.1:1883` accesible. |
| Conectividad MQTT por IP LAN | `192.168.0.108:1883` accesible. |
| Suscripción MQTT de observación | Sin mensajes en `flota/#` durante 3 s. |
| RabbitMQ | Puertos 5672 y 15672 cerrados. |
| API | Puerto 8080 cerrado. |
| Python | 3.13.13 por defecto. |
| `paho-mqtt` | 2.2.0 en Python 3.13. |
| `pika` | Ausente. |
| Java | `java` 1.8.0_491; `javac` 21.0.9. |
| Maven | No instalado. |
| Docker | CLI presente; daemon no disponible. |
| Sintaxis Python | Correcta en los tres scripts. |

### 18.2 Inferido del código

- El puente entregaría mensajes a las colas correctas mediante el exchange por defecto.
- `GpsConsumer` registraría los mensajes GPS.
- `AlertConsumer` reenviaría alertas a `cola.notificaciones`.
- La API devolvería datos fijos.
- El suscriptor SQLite guardaría en `telemetria.db`.

### 18.3 No verificado

- Recorrido completo sensores → MQTT → puente → RabbitMQ → consumidores.
- Declaración efectiva de exchange, colas y bindings en RabbitMQ.
- Persistencia real de mensajes.
- Consumo y acumulación en `cola.notificaciones`.
- Consultas HTTP reales.
- Conexión desde otras computadoras.

### 18.4 Por qué no se declara éxito

Obtener un HTTP 200 o compilar no demuestra que la telemetría se haya almacenado ni que el flujo completo funcione. En esta revisión no se ejecutó el sistema completo y, además, el código no implementa el almacenamiento ni una API basada en datos reales.

---

## 19. Evidencias disponibles

- Estructura de archivos y rutas del proyecto.
- Contenido de `docker-compose.yml`, `mosquitto.conf`, `application.properties`, `pom.xml`.
- Código de los tres scripts Python.
- Código de `RabbitMQConfig`, `GpsConsumer`, `AlertConsumer`, `FleetController` y `GpsMessage`.
- Salida de `java -version`, `javac -version`, `python --version`, `pip show paho-mqtt`.
- Salida de `Test-NetConnection` para 1883, 5672, 15672 y 8080.
- Salida de `Get-NetTCPConnection`.
- Salida de `mosquitto_sub` sin mensajes.
- Salida de `docker info` y `docker compose config`.
- Estado de Git y huellas SHA-256 del inventario inicial.

No se dispone de capturas de pantalla del sistema en funcionamiento.

---

## 20. Capturas pendientes

| Captura | Qué debe mostrar | Cómo obtenerla |
|---|---|---|
| 1. Broker MQTT activo | Servicio Mosquitto en ejecución y puerto 1883 escuchando | `Get-Service mosquitto`; `Get-NetTCPConnection -LocalPort 1883` |
| 2. Publicación MQTT | Mensajes `flota/VH-001/...` llegando | `mosquitto_sub -h <IP_SERVIDOR> -t "flota/#" -v` |
| 3. Colas en RabbitMQ | Colas `cola.gps.telemetria`, `cola.alertas.temperatura`, `cola.combustible.nivel`, `cola.notificaciones` | Consola `http://<IP_SERVIDOR>:15672` → Queues |
| 4. Exchange y bindings | `exchange.fleet` y sus bindings | Consola RabbitMQ → Exchanges → `exchange.fleet` |
| 5. Log de `GpsConsumer` | Mensaje “GPS recibido desde la red” | Consola de Spring Boot |
| 6. Log de `AlertConsumer` | Alertas de temperatura/combustible y reenvío | Consola de Spring Boot |
| 7. Acumulación en notificaciones | Mensajes en `cola.notificaciones` sin consumidor | Consola RabbitMQ → Queues → `cola.notificaciones` |
| 8. API de estado | JSON de `/api/fleet/status` | `Invoke-RestMethod http://<IP_SERVIDOR>:8080/api/fleet/status` |
| 9. API de telemetría | JSON de `/api/fleet/vehicle/VH-001/telemetria` | `Invoke-RestMethod http://<IP_SERVIDOR>:8080/api/fleet/vehicle/VH-001/telemetria` |
| 10. Base SQLite | Tablas y filas de `telemetria.db` | Abrir la base con una herramienta SQLite o `sqlite3` |
| 11. Fallo del puente sin `pika` | `ModuleNotFoundError: No module named 'pika'` | `python mqtt_rabbitmq_bridge.py` en el entorno actual |

No se inventaron capturas ni resultados.

---

## 21. Conclusiones

1. El proyecto contiene los componentes conceptuales de la práctica: simulador, broker MQTT, puente, broker AMQP, consumidores Spring Boot y API REST.
2. El broker MQTT nativo funciona y es accesible localmente y por la IP LAN de este equipo.
3. El sistema completo no pudo verificarse: falta `pika`, RabbitMQ no está activo, la API no está activa y no hay Maven/JDK 17 en el PATH.
4. La adaptación por IP no está implementada: los scripts usan `localhost` y Spring no declara el host del broker.
5. El almacenamiento real no está implementado en Spring; SQLite es un camino paralelo.
6. La API devuelve datos fijos; no consulta telemetría.
7. El exchange `exchange.fleet` y sus bindings están declarados, pero el puente usa el exchange por defecto.
8. `cola.notificaciones` no tiene consumidor.
9. No hay frontend ni documentación local de ejecución.
10. La copia no está lista para ejecutarse tal cual como sistema distribuido entre computadoras; requiere completar configuración, dependencias y funcionalidades.

---

## 22. Notas para las cuatro preguntas de control

### 22.1 Exchanges

- **Implementado:** `RabbitMQConfig.java` declara `exchange.fleet` como `DirectExchange` durable.
- **Implementado:** el puente publica con `exchange=""`, es decir, exchange por defecto.
- **Diferencia:** las routing keys `gps.routing`, `temp.alert` y `fuel.routing` están declaradas en bindings, pero no se usan en la publicación.
- **Recomendación:** si se quiere usar la topología directa, publicar a `exchange.fleet` con la clave correspondiente. Si se mantiene el exchange por defecto, documentar que los bindings no participan.

### 22.2 Colas durables

- **Implementado:** las cuatro colas se declaran con `durable=true` en `RabbitMQConfig.java`; el puente declara tres colas durables y publica con `delivery_mode=2`.
- **Limitación:** el `docker-compose.yml` no define volumen para RabbitMQ; un contenedor recreado perdería datos.
- **Limitación:** el Mosquitto activo no usa la configuración de persistencia del proyecto.
- **Diferencia:** durabilidad de cola/mensaje no equivale a persistencia de la aplicación; Spring no guarda telemetría en una base.
- **Recomendación:** añadir volumen persistente a RabbitMQ y definir una política de retención para `cola.notificaciones`.

### 22.3 Publicación/suscripción frente a punto a punto

- **MQTT:** modelo publicación/suscripción. El simulador publica en topics y todos los suscriptores interesados reciben copia (el puente y, si se ejecuta, `mqtt_subscriber`). El broker desacopla productores y consumidores.
- **RabbitMQ:** modelo de colas. Un mensaje de una cola se entrega a un consumidor; si hay varios consumidores en la misma cola, compiten y cada mensaje va a uno solo. Es punto a punto a nivel de cola.
- **Puente:** traduce pub/sub MQTT a colas AMQP. Por eso el mismo dato MQTT puede llegar a SQLite y a RabbitMQ sin que el sensor lo sepa.
- **Excepción:** el exchange por defecto entrega a una cola concreta; no es un fan-out. Para fan-out real en RabbitMQ se necesitaría un exchange tipo fanout y varias colas enlazadas.

### 22.4 Seguridad MQTT y RabbitMQ

- **Implementado en MQTT:** `allow_anonymous true` tanto en el archivo del proyecto como en la configuración nativa observada. No hay TLS, usuario ni ACL.
- **Implementado en RabbitMQ:** no hay configuración de credenciales en el proyecto; se usarían las credenciales por defecto de la instalación. La consola de administración se publica en `15672`.
- **Riesgo:** cualquier cliente con acceso de red al puerto 1883 puede publicar o suscribirse; la consola de RabbitMQ queda expuesta si se levanta el contenedor.
- **Recomendación:** deshabilitar anónimo en MQTT, usar autenticación y TLS; crear usuarios/permisos específicos en RabbitMQ, no usar credenciales por defecto y restringir los puertos por firewall.
- **Diferencia:** estas son recomendaciones, no medidas implementadas. No se aplicó ninguna.

---

## 23. Referencias de consulta

Las siguientes son documentación oficial de las herramientas identificadas; no se usaron para inventar resultados:

- Eclipse Mosquitto: documentación de `mosquitto.conf` y clientes.
- RabbitMQ: documentación de exchanges, colas, bindings, durabilidad y autenticación.
- Spring AMQP: documentación de `@RabbitListener`, `RabbitTemplate` y declaración de colas.
- Eclipse Paho: documentación del cliente MQTT para Python.
- Docker Compose: referencia de archivos Compose.

No se incluyen enlaces a repositorios Git del proyecto porque no se encontraron en los archivos revisados.
