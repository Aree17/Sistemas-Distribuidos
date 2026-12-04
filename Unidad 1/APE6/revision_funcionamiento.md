# Revisión de funcionamiento — APE6 (Práctica 006, Parte 2)

## Alcance y método

- **Objeto revisado:** copia local del proyecto de mensajería distribuida con MQTT y RabbitMQ/Spring Boot ubicada en `Unidad 1/APE6`.
- **Tipo de intervención:** diagnóstico y documentación, sin modificar código, configuración, dependencias, red, puertos, credenciales, Docker ni bases de datos.
- **Fecha de observación:** 2026-11-08, aproximadamente 10:45 (UTC-05:00).
- **Equipo de observación:** Windows 11 Home 10.0.26200, hostname `Are`, IP LAN observada `192.168.0.108` en la interfaz Wi-Fi. Esta IP **no está declarada en el proyecto** y no se pudo confirmar que sea la del equipo servidor.
- **Límite principal:** solo se dispone de este equipo. No se verificó acceso desde otras computadoras ni se dispone de un entorno de prueba aislado para publicar, consumir o persistir mensajes con efectos.

> La revisión distingue entre lo **observado en ejecución**, lo **inferido del código** y lo que quedó **pendiente**. No se afirma funcionamiento integral del sistema.

---

## 1. Inventario y estado inicial

### 1.1 Raíz y estructura

La carpeta revisada contiene:

| Elemento | Tipo | Función aparente |
|---|---|---|
| `docker-compose.yml` | configuración | Define contenedores Mosquitto y RabbitMQ. |
| `mosquitto/config/mosquitto.conf` | configuración | Configuración prevista para el Mosquitto de Docker. |
| `sensor_simulador.py` | script Python | Publica telemetría simulada por MQTT. |
| `mqtt_subscriber.py` | script Python | Se suscribe a MQTT y guarda datos en SQLite local. |
| `mqtt_rabbitmq_bridge.py` | script Python | Puente MQTT → RabbitMQ. |
| `fleet-monitor/` | proyecto Maven/Spring Boot | Consumidores AMQP, configuración RabbitMQ y API REST. |
| `tasks.md` | enunciado | No forma parte funcional del sistema. |
| `gitignore.txt` | archivo de texto | Contiene comandos `echo`, no reglas de ignorado. |

No existen:

- `README.md` propio del APE6 ni instrucciones locales (`AGENTS.md`, `CONTRIBUTING.md`, etc.).
- Archivo `.env`, `.gitignore` real ni plantilla de variables.
- `mvnw` sin extensión (solo `mvnw.cmd` y `mvnw.txt`).
- Carpeta `mosquitto/data`, base `telemetria.db`, migraciones, entidades JPA ni repositorios.
- Frontend, plantillas HTML, recursos estáticos de interfaz ni documentación de API.
- Configuración de IP del servidor, usuario/contraseña de RabbitMQ, TLS o autenticación MQTT.

### 1.2 Estado de Git

- Repositorio Git en `C:\Users\Are\Desktop\Sistemas-Distribuidos`.
- Último commit observado: `b8a881fcd408b3ceb783990b5aac600d4f70c0aa` (`Practica Completa`).
- `git status --short` mostró únicamente `?? tasks.md`; no había cambios ni archivos borrados en el resto del proyecto.
- No se hicieron commits, resets ni limpiezas.

### 1.3 Huellas SHA-256 del estado inicial

Se generó un inventario fuera del proyecto en:

`C:\Users\Are\AppData\Local\Temp\opencode\ape6_review\inventory_before.txt`

Huellas registradas (no se divulgó contenido de archivos):

```text
21AEB2BF3ABC00A20445212E7DF708D7F7AC2231DA8695871FBE6489E3EC3031  docker-compose.yml
E475C49E0CB54793FEF372F979672F56BFE7D272B981AD6F5EBD5E50E08EE1DD  fleet-monitor\.mvn\wrapper\maven-wrapper.properties
5775A77AD2F6D12DDE053A3FB0CCA4309189163F0888F4E7E984CD0AB327028B  fleet-monitor\gitattributes.txt
D3267623C0BA9E88B67CD2A9503DE5C6362BA29C920C4051E4C9C0C84A69CFF6  fleet-monitor\gitignore.txt
4A361E1374A3E5AD6D03E18E9ADC0CF181AC5058AC6203B76F0BA3B456B56481  fleet-monitor\mvnw.cmd
CAE96CEF89EBEA3531221F4AE17C23CF8EDF67D00EAE8306D4186AE1BBED4D02  fleet-monitor\mvnw.txt
13852AB51D279428D4C24EC02928BD72BD785253930668B3803D7C1ACFFC62EA  fleet-monitor\pom.xml
0BF780973BDC2BD5140A74C2FF01D0BE36DE2043CE53A106068579CCD96C59F8  fleet-monitor\src\main\java\com\fleet\monitor\config\RabbitMQConfig.java
2003C2A8A45C172BBCEEE33EAA3042916C209283D8FD8E9C89C1470DCF294BBD  fleet-monitor\src\main\java\com\fleet\monitor\consumer\AlertConsumer.java
FBA8F9DD95C7EDB3E0DBED06F69D2C9FF01CB432AD7D2CBF4F51793F4268E1BE  fleet-monitor\src\main\java\com\fleet\monitor\consumer\GpsConsumer.java
8D0699129E9AB72AEE08EE030DF1A62EC3D7525FF9AD3BF85343839D0D519C50  fleet-monitor\src\main\java\com\fleet\monitor\controller\FleetController.java
2C7B05F4813FD3AC87D293F1ECFAD83935E1EBFBE8B6E846D49F40E2C601F328  fleet-monitor\src\main\java\com\fleet\monitor\FleetMonitorApplication.java
CB71CF63CE26E213EE7050E3A58BA0BCED8A2BBB7E108781600549F00DC851BC  fleet-monitor\src\main\java\com\fleet\monitor\model\GpsMessage.java
50B28A321638FF6B036262972CEFE8B9699F93EC4858803D209A62947152F83C  fleet-monitor\src\main\resources\application.properties
C0323E1A968B3437795A5BD46E16BCAED83A4F8F3F75003E60446FD42B30F56B  fleet-monitor\src\test\java\com\fleet\monitor\FleetMonitorApplicationTests.java
D3267623C0BA9E88B67CD2A9503DE5C6362BA29C920C4051E4C9C0C84A69CFF6  gitignore.txt
B090AB3292C5D01E0B99C6E29B97D561644662273C3F95BBA5233F9ACD40CE4B  mosquitto\config\mosquitto.conf
EE31046396958FDE8B887282C520C03933617C092E2F9372D01A871E05526DFA  mqtt_rabbitmq_bridge.py
D64CC7B67ED5A8B06D87284AB91F01381DF94AF1128453DB9FCA774F27152256  mqtt_subscriber.py
04E97CECDE3E0D15913A37459D62120548402896FE303C126C315F75F4B641A7  sensor_simulador.py
6F6E5CB520A9806727A6D7CAE8BBDCC6B678CA5A2F0672423741F50AC5E696EC  tasks.md
```

### 1.4 Dependencias de la computadora de origen y rastros de traslado

- No se encontraron rutas absolutas de origen dentro del código.
- No se encontraron entornos virtuales copiados ni archivos `requirements.txt`.
- Los tres scripts Python fijan `BROKER = "localhost"` y `RABBITMQ_HOST = "localhost"`; por tanto, la adaptación por IP **no está materializada en el código**.
- `application.properties` solo declara `spring.application.name=fleet-monitor`; no declara host, puerto, usuario ni contraseña de RabbitMQ. Spring AMQP usaría los valores por defecto de `localhost:5672`.
- No hay variables de entorno requeridas declaradas.
- Dependencias de ejecución no presentes en esta máquina: paquete Python `pika`, RabbitMQ, Maven y daemon de Docker.
- Dependencias presentes: Python 3.13, `paho-mqtt`, JDK 21 (`javac`), cliente Docker y Mosquitto nativo.
- El archivo `gitignore.txt` no funciona como `.gitignore`; contiene cuatro líneas con `echo ... >> .gitignore`.

---

## 2. Arquitectura real reconstruida

### 2.1 Componentes encontrados

| Componente | Archivo(s) | Dónde se ejecuta según el código | Función |
|---|---|---|---|
| Simulador de sensores | `sensor_simulador.py` | Cliente o servidor con broker local | Publica GPS, temperatura y combustible de `VH-001`, `VH-002`, `VH-003` cada 5 s. |
| Broker MQTT | Mosquitto nativo instalado + `mosquitto/config/mosquitto.conf` (no usado por el servicio nativo) | Servidor | Recibe publicaciones y las distribuye a suscriptores. |
| Suscriptor MQTT con SQLite | `mqtt_subscriber.py` | Equipo donde se ejecute | Guarda GPS, temperatura y combustible en `telemetria.db` local. |
| Puente MQTT → AMQP | `mqtt_rabbitmq_bridge.py` | Equipo donde se ejecute | Se suscribe a `flota/#`, filtra y publica en colas de RabbitMQ. |
| Broker RabbitMQ | `docker-compose.yml` (servicio `rabbitmq`) | Servidor | Almacena y entrega mensajes AMQP. |
| Consumidores Spring Boot | `FleetMonitorApplication.java`, `GpsConsumer.java`, `AlertConsumer.java` | Servidor | Leen colas de RabbitMQ. |
| Configuración AMQP | `config/RabbitMQConfig.java` | Servidor | Declara exchange, colas y bindings. |
| API REST | `controller/FleetController.java` | Servidor | Expone dos rutas con datos fijos. |
| Persistencia Spring | `pom.xml` (JPA + H2) | Servidor | Dependencias presentes, pero sin entidades, repositorios ni uso real. |
| Frontend | — | — | No existe. |

### 2.2 Flujos reales

1. `sensor_simulador.py` publica en:
   - `flota/{vehicle_id}/gps`
   - `flota/{vehicle_id}/temperatura`
   - `flota/{vehicle_id}/combustible`
2. `mqtt_subscriber.py` se suscribe a `flota/+/gps`, `flota/+/temperatura` y `flota/+/combustible`, y escribe en SQLite local. Es un camino paralelo, no integrado con Spring.
3. `mqtt_rabbitmq_bridge.py` se suscribe a `flota/#` y publica en RabbitMQ usando el **exchange por defecto** (`exchange=""`), con `routing_key` igual al nombre de la cola:
   - `cola.gps.telemetria`
   - `cola.alertas.temperatura` (solo si `temperature > 4`)
   - `cola.combustible.nivel` (solo si `fuel_level < 20`)
4. `GpsConsumer` consume `cola.gps.telemetria` y solo registra el mensaje en el log; no persiste.
5. `AlertConsumer` consume `cola.alertas.temperatura` y `cola.combustible.nivel`, registra la alerta y reenvía el mensaje a `cola.notificaciones` mediante el exchange por defecto.
6. `cola.notificaciones` se declara durable, pero no tiene consumidor en el código.
7. `FleetController` responde datos fijos; no consulta RabbitMQ, SQLite ni H2.

### 2.3 Tabla de origen, destino, protocolo, host, puerto y finalidad

| Origen | Destino | Protocolo | Host/IP configurado | Puerto | Finalidad |
|---|---|---|---|---|---|
| Simulador | Mosquitto | MQTT | `localhost` en código | 1883 | Publicar telemetría simulada. |
| Suscriptor SQLite | Mosquitto | MQTT | `localhost` en código | 1883 | Recibir telemetría y guardar en SQLite. |
| Puente | Mosquitto | MQTT | `localhost` en código | 1883 | Recibir `flota/#`. |
| Puente | RabbitMQ | AMQP 0-9-1 | `localhost` en código | 5672 | Publicar en colas. |
| Spring Boot | RabbitMQ | AMQP 0-9-1 | Valor por defecto de Spring (`localhost`) | 5672 | Consumir colas. |
| Navegador/cliente | API Spring | HTTP | Sin configurar; por defecto `0.0.0.0:8080` si se inicia | 8080 | Consultar estado y telemetría (datos fijos). |
| Docker Compose | Contenedor Mosquitto | TCP publicado | Todas las interfaces del host | 1883 y 9001 | Publicar broker MQTT (el 9001 no tiene listener WebSocket en la configuración). |
| Docker Compose | Contenedor RabbitMQ | TCP publicado | Todas las interfaces del host | 5672 y 15672 | AMQP y consola de administración. |

### 2.4 Distinción entre `localhost`, contenedores y red de equipos

- En el **código Python** y en la **configuración por defecto de Spring**, el destino es `localhost`. Eso solo funciona si el componente y el broker están en la misma computadora.
- El Mosquitto **nativo** observado escucha en `0.0.0.0:1883`, por lo que sí acepta conexiones por la IP de este equipo (`192.168.0.108`). No se verificó desde otra computadora.
- RabbitMQ no está en ejecución. Si se levantara con el `docker-compose.yml`, publicaría `5672` y `15672` en todas las interfaces del host, pero no se comprobó.
- Spring Boot, si se inicia, escucharía por defecto en todas las interfaces; no se inició.
- La adaptación declarada “una computadora como servidor y los equipos se conectan por su IP” **no se refleja en los archivos actuales**: no hay IP del servidor, ni perfil de configuración, ni variables de entorno. La única IP LAN observada es `192.168.0.108`, pero no está confirmada como servidor.
- El comentario de `GpsConsumer.java` menciona un campo `laptop_origen`, pero ni el simulador ni el puente lo generan. No se debe suponer que ese campo existe en los mensajes reales.

---

## 3. Comprobación del entorno y conectividad

### 3.1 Versiones y herramientas observadas

| Comprobación | Comando (sin secretos) | Resultado observado | Estado |
|---|---|---|---|
| Sistema operativo | `Get-CimInstance Win32_OperatingSystem` | Windows 11 Home, 10.0.26200, 64 bits | VERIFICADO |
| Git | `git rev-parse HEAD`; `git status --short` | Commit `b8a881f…`; solo `?? tasks.md` | VERIFICADO |
| Java en PATH | `java -version` | Java 1.8.0_491 | FALLÓ para un proyecto Java 17 |
| `javac` | `javac -version` | 21.0.9 | VERIFICADO |
| `JAVA_HOME` | `$env:JAVA_HOME` | Vacío | FALLÓ |
| Maven | `mvn -version` | No reconocido | FALLÓ |
| Wrapper Maven | archivos `.mvn/wrapper` y `mvnw.cmd` | Wrapper 3.3.4, distribución 3.10.0; no hay Maven descargado en caché | NO EJECUTADO |
| Python por defecto | `python --version` | 3.13.13 | VERIFICADO |
| Python alternativo | `py --version` | 3.14.4 | VERIFICADO |
| `paho-mqtt` en Python 3.13 | `python -m pip show paho-mqtt` | 2.2.0 | VERIFICADO |
| `paho-mqtt` en Python 3.14 | `py -3.14 -m pip show paho-mqtt` | No encontrado | FALLÓ |
| `pika` en Python 3.13 | `python -m pip show pika` e `import pika` | No encontrado / `ModuleNotFoundError` | FALLÓ |
| Docker CLI | `docker --version` | 29.6.2 | VERIFICADO |
| Docker Compose | `docker compose version` | v5.3.1 | VERIFICADO |
| Daemon Docker | `docker info`; `docker ps` | No conecta con `dockerDesktopLinuxEngine`; WSL `docker-desktop` detenido | FALLÓ |
| Mosquitto nativo | servicio `mosquitto`; `mosquitto_sub --help` | Servicio Running/Automatic; cliente 2.1.2 | VERIFICADO |
| RabbitMQ | servicio, `rabbitmqctl`, puertos | No instalado/servicio; puerto 5672 cerrado | FALLÓ |
| API Spring | `Test-NetConnection 127.0.0.1:8080` | Cerrado | FALLÓ |
| Compose sintaxis | `docker compose -f docker-compose.yml config` | Válido; advertencia de `version` obsoleta | VERIFICADO |

### 3.2 Puertos en escucha

| Puerto | Dirección | Proceso | Estado |
|---|---|---|---|
| 1883 | `0.0.0.0` | `mosquitto.exe` (PID 5364) | VERIFICADO |
| 9001 | — | — | FALLÓ / no escucha |
| 5672 | — | — | FALLÓ |
| 15672 | — | — | FALLÓ |
| 8080 | — | — | FALLÓ |

### 3.3 Conectividad TCP

| Prueba | Resultado | Interpretación |
|---|---|---|
| `Test-NetConnection 127.0.0.1 -Port 1883` | `True` | MQTT local accesible. |
| `Test-NetConnection 192.168.0.108 -Port 1883` | `True` | MQTT accesible por la IP LAN de este equipo. |
| `Test-NetConnection 192.168.0.108 -Port 5672` | `False` | RabbitMQ no accesible. |
| `Test-NetConnection 192.168.0.108 -Port 15672` | `False` | Consola RabbitMQ no accesible. |
| `Test-NetConnection 192.168.0.108 -Port 8080` | `False` | API no accesible. |
| `mosquitto_sub -h 127.0.0.1 -t 'flota/#' -v -W 3 -C 5` | Exit 0, sin mensajes | No había publicaciones activas durante la ventana de observación. |

La prueba MQTT fue solo de lectura: no publicó, no retuvo mensajes ni modificó el broker.

### 3.4 Firewall observado

- Reglas entrantes habilitadas para Mosquitto en el puerto 1883 (`Mosquitto MQTT 1883`, perfil Private; `MQTT Mosquitto 1883`, perfil Any).
- Reglas para `java.exe`/`javaw.exe` en perfiles Public.
- No se observaron reglas específicas para RabbitMQ.
- No se modificó ninguna regla.

### 3.5 Alcance de la verificación de red

- **Verificado:** acceso local y acceso desde la propia IP LAN a Mosquitto.
- **No verificado:** acceso desde otra computadora, resolución de nombres, rutas entre subredes, firewall del servidor remoto, conectividad a RabbitMQ y a la API.
- **No confirmado:** cuál equipo es el servidor y cuál es su IP. El proyecto no lo declara.

---

## 4. Validación de la implementación

### 4.1 Correspondencia con las actividades 5 a 8

| Actividad | Implementación encontrada | Estado de la evidencia |
|---|---|---|
| 5. Exchange, colas y bindings | `RabbitMQConfig.java`: `exchange.fleet` tipo Direct; colas `cola.gps.telemetria`, `cola.alertas.temperatura`, `cola.combustible.nivel`, `cola.notificaciones`; bindings `gps.routing`, `temp.alert`, `fuel.routing`. | Inferido del código; no verificado en RabbitMQ porque no está en ejecución. |
| 6. Procesamiento y almacenamiento de GPS | `GpsConsumer.java` solo hace `log.info`; no hay entidad JPA, repositorio ni guardado. `GpsMessage.java` no se usa. | Inferido del código; almacenamiento no implementado en Spring. |
| 7. Alertas y notificaciones | `AlertConsumer.java` consume temperatura/combustible, registra y reenvía a `cola.notificaciones`. | Inferido del código; no verificado en ejecución. |
| 8. API | `FleetController.java` expone dos rutas con datos fijos. | Inferido del código; API no estaba en ejecución. |

### 4.2 Exchange, colas, bindings y routing keys

| Elemento | Tipo/durabilidad | Declarado en | Productor real | Consumidor real | Observación |
|---|---|---|---|---|---|
| `exchange.fleet` | Direct, durable por defecto | `RabbitMQConfig.java:15-18` | Ninguno en el código actual | — | El puente no lo usa. |
| `cola.gps.telemetria` | Durable | `RabbitMQConfig.java:20-23`; también `mqtt_rabbitmq_bridge.py:13` | Puente, exchange por defecto, routing key = nombre de cola | `GpsConsumer.java:13-14` | Funciona por exchange por defecto, no por `gps.routing`. |
| `cola.alertas.temperatura` | Durable | `RabbitMQConfig.java:25-28`; puente `:14` | Puente si `temperature > 4` | `AlertConsumer.java:19-20` | La clave `temp.alert` no se usa. |
| `cola.combustible.nivel` | Durable | `RabbitMQConfig.java:30-33`; puente `:15` | Puente si `fuel_level < 20` | `AlertConsumer.java:25-26` | La clave `fuel.routing` no se usa. |
| `cola.notificaciones` | Durable | `RabbitMQConfig.java:35-38` | `AlertConsumer.java:22` y `:28` | Ninguno | Los mensajes se acumularían sin consumidor. |
| `gps.routing` | Routing key | `RabbitMQConfig.java:42` | Ninguno | — | Binding declarado pero no utilizado por el puente. |
| `temp.alert` | Routing key | `RabbitMQConfig.java:47` | Ninguno | — | Binding declarado pero no utilizado. |
| `fuel.routing` | Routing key | `RabbitMQConfig.java:52` | Ninguno | — | Binding declarado pero no utilizado. |

**Diferencia legítima/documentada:** el diseño declara un exchange directo y claves de enrutamiento, pero el puente publica contra el exchange por defecto usando el nombre de la cola como routing key. Esto entrega mensajes correctamente a las colas declaradas, pero deja el exchange y los bindings sin uso. No se renombró ni se corrigió nada.

### 4.3 Formatos JSON y correspondencia productor–consumidor

Mensajes del simulador (`sensor_simulador.py:52-61`):

```json
{"vehicle_id":"VH-001","timestamp":"...","lat":-2.17,"lng":-79.92,"speed":45.3}
{"vehicle_id":"VH-001","timestamp":"...","temperature":6.2,"unit":"celsius"}
{"vehicle_id":"VH-001","timestamp":"...","fuel_level":15.4,"unit":"percent"}
```

Mensajes de alerta añadidos por el puente (`mqtt_rabbitmq_bridge.py:38-42` y `:52-55`):

```json
{"type":"TEMP_ALERT","message":"Temperatura excedida","vehicle_id":"VH-001","timestamp":"...","temperature":6.2,"unit":"celsius"}
{"type":"FUEL_LOW","message":"Combustible bajo","vehicle_id":"VH-001","timestamp":"...","fuel_level":15.4,"unit":"percent"}
```

Correspondencia:

- `GpsConsumer` recibe el JSON como `String` y lo registra; no lo deserializa.
- `AlertConsumer` recibe `String`, lo registra y lo reenvía sin transformar.
- `GpsMessage` tiene campos `laptopOrigen`, `vehicleId`, `timestamp`, `lat`, `lng`, `speed`, pero no se instancia ni se mapea. El simulador usa `vehicle_id` (snake_case) y no envía `laptop_origen`.
- El suscriptor SQLite espera `vehicle_id`, `lat`, `lng`, `speed`, `timestamp`, `temperature`, `unit`, `fuel_level`, y coincide con el simulador.
- El puente usa `temperature` y `fuel_level`; coincide con el simulador.

### 4.4 Umbrales y comportamiento de alertas

- Temperatura: alerta si `temperature > 4` (`mqtt_rabbitmq_bridge.py:37`).
- Combustible: alerta si `fuel_level < 20` (`mqtt_rabbitmq_bridge.py:50`).
- El simulador genera temperatura entre -5 y 8 y combustible entre 10 y 100, por lo que ambos tipos de alerta pueden ocurrir.
- El suscriptor SQLite también imprime alertas locales con los mismos umbrales (`mqtt_subscriber.py:66-67` y `:75-76`), pero no las envía a RabbitMQ.

### 4.5 Almacenamiento

- **Spring Boot:** no hay almacenamiento real. `GpsConsumer` solo registra. No hay entidad `@Entity`, repositorio `JpaRepository`, `save(...)` ni configuración de datasource. H2 está como dependencia runtime y JPA está en el `pom.xml`, pero no se usa.
- **Suscriptor Python:** guarda en SQLite local `telemetria.db` con tablas `gps_data`, `temp_data` y `fuel_data` (`mqtt_subscriber.py:9-46`). Este archivo se crea en el directorio de ejecución; no se encontró en la copia revisada.
- **API:** no lee ninguna de las dos fuentes; devuelve valores fijos.

### 4.6 API REST

Rutas confirmadas por código (`FleetController.java`):

| Método y ruta | Respuesta real del código | ¿Datos persistidos? |
|---|---|---|
| `GET /api/fleet/status` | `totalVehicles=3`, `activeAlerts=2`, `timestamp=new Date()` | No; valores fijos. |
| `GET /api/fleet/vehicle/{id}/telemetria` | Lista con el texto `"Datos de telemetria para " + id` | No; valor fijo. |

No se ejecutaron porque el servicio no estaba en ejecución. Aunque se obtuviera HTTP 200, no demostraría que la telemetría esté almacenada.

### 4.7 Frontend

No existe frontend en el proyecto. No se creó ninguno.

### 4.8 Compilación y pruebas

| Prueba | Ejecución | Resultado | Estado |
|---|---|---|---|
| Sintaxis Python de los tres scripts | `python -m py_compile` en copia temporal | Exit 0 | VERIFICADO (sintaxis) |
| Importación de `sensor_simulador` y `mqtt_subscriber` | `python -c "import ..."` en copia temporal | OK | VERIFICADO |
| Importación de `pika` | `python -c "import pika"` | `ModuleNotFoundError` | FALLÓ |
| Compilación Maven | `mvn` / `mvnw.cmd` | No ejecutada: Maven no instalado, wrapper sin distribución local y dependencias no disponibles en `~/.m2` | NO EJECUTADO |
| Prueba `contextLoads` | `mvn test` | No ejecutada por la misma causa | NO EJECUTADO |
| Endpoints API | `curl`/`Invoke-WebRequest` | No ejecutados: servicio apagado | NO EJECUTADO |
| Recorrido completo sensores → MQTT → puente → RabbitMQ → consumidores → API | — | No ejecutado: faltan `pika`, RabbitMQ y API; no hay entorno aislado | NO EJECUTADO |

**Observado en ejecución:** Mosquitto nativo escuchando; Python y `paho` disponibles; puertos RabbitMQ/API cerrados; sin publicaciones MQTT en la ventana observada; Docker CLI sin daemon.

**Inferido del código:** el puente y los consumidores están escritos para funcionar con los nombres de cola actuales; el exchange directo no se usa; el GPS no se persiste; la API es estática.

---

## 5. Problemas identificados

### 5.1 Errores o bloqueos de código/dependencias

| ID | Ubicación | Causa confirmada o hipótesis | Solución sugerida (no aplicada) |
|---|---|---|---|
| P1 | `mqtt_rabbitmq_bridge.py:3` | **Confirmada:** `pika` no está instalado; el script no puede importarse ni arrancar. | Instalar `pika` en un entorno virtual del equipo que ejecutará el puente. |
| P2 | `GpsConsumer.java:14-20` | **Confirmada por código:** solo registra el mensaje; no guarda. | Implementar entidad/repositorio y persistencia; no forma parte de esta revisión. |
| P3 | `FleetController.java:11-25` | **Confirmada por código:** respuestas fijas, sin consulta a datos. | Conectar la API a la persistencia real. |
| P4 | `mqtt_rabbitmq_bridge.py:30-61` | **Confirmada por código:** publica al exchange por defecto, no a `exchange.fleet`; los bindings y routing keys quedan sin uso. | Publicar a `exchange.fleet` con `gps.routing`, `temp.alert` y `fuel.routing`, o documentar formalmente el uso del exchange por defecto. |
| P5 | `AlertConsumer.java:22,28` | **Confirmada por código:** `cola.notificaciones` no tiene consumidor; los mensajes se acumulan. | Definir un consumidor de notificaciones o una política de retención. |
| P6 | `GpsConsumer.java:16` y `GpsMessage.java` | **Confirmada por código:** se menciona `laptop_origen`, pero el simulador no lo envía. | Añadir el campo en el productor si se requiere, o eliminar la expectativa. |
| P7 | `mqtt_subscriber.py` | **Confirmada por código:** guarda en SQLite local, sin integración con Spring ni con la API. | Definir si SQLite es el almacenamiento oficial o si se usará la base de Spring. |
| P8 | `fleet-monitor/pom.xml:7-9` | **Confirmada:** Spring Boot 4.1.2 y Java 17 son coherentes con el `pom`, pero el `java` por defecto es 8. | Configurar `JAVA_HOME` a un JDK 17+ (hay JDK 21 instalado). |
| P9 | `fleet-monitor/src/test/.../FleetMonitorApplicationTests.java:1` | **Hipótesis:** el paquete `com.fleet.monitor.fleet_monitor` no coincide con la ruta física ni con el paquete principal; podría funcionar por búsqueda ascendente de `@SpringBootConfiguration`, pero es inconsistente. | Unificar paquete y ruta; no aplicado. |

### 5.2 Problemas del traslado entre computadoras

| ID | Ubicación | Causa confirmada o hipótesis | Solución sugerida (no aplicada) |
|---|---|---|---|
| T1 | `sensor_simulador.py:7-8`, `mqtt_subscriber.py:6-7`, `mqtt_rabbitmq_bridge.py:5-7` | **Confirmada por código:** `localhost` fijo. En un equipo cliente apunta a sí mismo, no al servidor. | Externalizar host/puerto a variables de entorno o configuración; usar la IP del servidor. |
| T2 | `fleet-monitor/src/main/resources/application.properties` | **Confirmada:** no declara `spring.rabbitmq.host`; se usará `localhost` por defecto. | Configurar el host de RabbitMQ para el servidor o para el equipo donde se ejecute. |
| T3 | Entorno | **Confirmada:** Maven no está instalado y `mvnw.cmd` necesitaría descargar Maven 3.10.0 y dependencias. | Ejecutar el wrapper con conectividad y JDK 17+, o instalar Maven. |
| T4 | Entorno | **Confirmada:** RabbitMQ no está en ejecución; no hay servicio ni contenedor activo. | Levantar RabbitMQ en el servidor (Docker o instalación nativa). |
| T5 | Entorno | **Confirmada:** daemon de Docker no disponible; WSL `docker-desktop` detenido. | Iniciar Docker Desktop/WSL o usar los servicios nativos. |
| T6 | `docker-compose.yml:7-9` + Mosquitto nativo | **Confirmada:** el Mosquitto nativo ya ocupa `1883`; si se levanta el contenedor, habrá conflicto de puerto. | Elegir un solo broker o cambiar el puerto publicado; no aplicado. |
| T7 | `mosquitto/config/mosquitto.conf` vs servicio nativo | **Confirmada:** el servicio nativo usa `C:\Program Files\Mosquitto\mosquitto.conf` (`listener 1883 0.0.0.0`, `allow_anonymous true`); no usa el archivo del proyecto (que declara `persistence true`). | Alinear la configuración activa con la del proyecto si se requiere persistencia. |
| T8 | `docker-compose.yml` | **Confirmada:** `version: '3.8'` es obsoleta para Compose v5; además no hay volumen para RabbitMQ. | Actualizar el archivo y añadir volumen si se requiere persistencia; no aplicado. |
| T9 | `docker-compose.yml:9` + `mosquitto.conf` | **Confirmada:** se publica `9001` pero la configuración no declara listener WebSocket. | Añadir listener WebSocket o retirar la publicación; no aplicado. |

### 5.3 Limitaciones de acceso y de entorno

- No se dispone del equipo servidor ni de las otras computadoras para probar la conexión por IP.
- No se conoce la IP real del servidor; `192.168.0.108` es solo la IP LAN de esta máquina.
- No hay un entorno de prueba separado para publicar/consumir mensajes con efectos. Por eso no se ejecutaron publicaciones, arranque de consumidores ni pruebas de persistencia.
- No se instalaron `pika`, Maven, RabbitMQ ni se inició Docker, conforme a las restricciones.
- No se ejecutaron migraciones ni se modificaron bases de datos.
- No se muestran contraseñas, tokens ni contenido de archivos de secretos.

---

## 6. Conclusión

**No pudo verificarse el funcionamiento integral del sistema en esta computadora.**

- **Funcionamiento parcial observado:** Mosquitto nativo está activo y responde en `127.0.0.1:1883` y en `192.168.0.108:1883`; los scripts Python tienen sintaxis válida; `paho-mqtt` 2.2.0 está instalado en Python 3.13.
- **Bloqueos confirmados:** falta `pika`; RabbitMQ no está en ejecución; la API no está en ejecución; no hay Maven ni JDK 17 en PATH; el daemon de Docker no está disponible; las dependencias Maven no están en la caché local.
- **Errores de código detectados (sin corregir):** GPS no se almacena; la API devuelve datos fijos; el exchange y los bindings declarados no son usados por el puente; `cola.notificaciones` no tiene consumidor; el campo `laptop_origen` no se produce.
- **Problemas del traslado:** `localhost` fijo en los tres scripts y en la configuración por defecto de Spring; ausencia de IP/configuración del servidor; dependencias no trasladadas; posible conflicto de puerto 1883 entre Mosquitto nativo y el contenedor.
- **Limitaciones de acceso:** no se probó desde otros equipos; no se confirmó la topología real de la red; no se dispone de un entorno aislado para pruebas con efectos.

En consecuencia, la copia **no está lista para ejecutarse tal cual como sistema distribuido entre computadoras**. El broker MQTT local sí funciona, pero el recorrido completo sensores → MQTT → puente → RabbitMQ → consumidores → almacenamiento/API no está verificado y, por código, tampoco está completo en la parte de almacenamiento y API.

---

## 7. Pruebas pendientes y comandos propuestos

> Los comandos siguientes son propuestas. No se ejecutaron sobre el entorno original. Reemplazar `<IP_SERVIDOR>`, `<USUARIO>`, `<CLAVE>`, `<RUTA_JAVA>` y `<RUTA_PROYECTO>` por los valores reales. No escribir contraseñas en la documentación ni en el historial de comandos.

### 7.1 En el servidor

1. Verificar que RabbitMQ esté activo y escuchando:
   ```powershell
   Test-NetConnection <IP_SERVIDOR> -Port 5672
   Test-NetConnection <IP_SERVIDOR> -Port 15672
   ```
2. Si se usa Docker Compose:
   ```powershell
   docker compose up -d rabbitmq
   docker compose ps
   ```
   **Precaución:** no levantar `mosquitto` del compose mientras el servicio nativo ocupe el puerto 1883.
3. Verificar colas, exchange y bindings en la consola de administración:
   ```text
   http://<IP_SERVIDOR>:15672
   ```
   Revisar `exchange.fleet`, `cola.gps.telemetria`, `cola.alertas.temperatura`,
   `cola.combustible.nivel` y `cola.notificaciones`.
4. Compilar y ejecutar Spring Boot con JDK 17+:
   ```powershell
   $env:JAVA_HOME = "<RUTA_JAVA_17_O_21>"
   cd <RUTA_PROYECTO>\fleet-monitor
   .\mvnw.cmd -B test
   .\mvnw.cmd -B spring-boot:run
   ```
   Registrar si Maven descarga dependencias y si la prueba `contextLoads` pasa.
5. Consultar la API solo cuando el servicio esté arriba:
   ```powershell
   Invoke-RestMethod http://<IP_SERVIDOR>:8080/api/fleet/status
   Invoke-RestMethod http://<IP_SERVIDOR>:8080/api/fleet/vehicle/VH-001/telemetria
   ```
   Recordar que, según el código, esas respuestas son fijas y no prueban persistencia.

### 7.2 En un equipo cliente

1. Comprobar conectividad TCP al servidor:
   ```powershell
   Test-NetConnection <IP_SERVIDOR> -Port 1883
   Test-NetConnection <IP_SERVIDOR> -Port 5672
   ```
2. En una **copia temporal** del proyecto (no en el original), ajustar el host de los scripts a `<IP_SERVIDOR>` y crear un entorno virtual:
   ```powershell
   python -m venv <RUTA_TEMPORAL>\venv
   <RUTA_TEMPORAL>\venv\Scripts\Activate.ps1
   python -m pip install paho-mqtt pika
   ```
3. Ejecutar primero el puente y observar que no falle por `pika` ni por conexión:
   ```powershell
   python mqtt_rabbitmq_bridge.py
   ```
4. Ejecutar el simulador en otra terminal:
   ```powershell
   python sensor_simulador.py
   ```
5. Observar tráfico MQTT sin publicar (solo lectura):
   ```powershell
   mosquitto_sub -h <IP_SERVIDOR> -t "flota/#" -v
   ```
6. Revisar en el servidor los logs de `GpsConsumer` y `AlertConsumer`, y el estado de las colas en la consola de RabbitMQ.
7. Si se quiere probar el suscriptor SQLite, ejecutarlo en una copia aislada y comprobar únicamente el archivo local:
   ```powershell
   python mqtt_subscriber.py
   ```

### 7.3 Pruebas con efectos que requieren entorno aislado

No ejecutar sobre las colas reales. Para publicar mensajes de prueba, crear un vhost/colas de prueba separados o un broker RabbitMQ de prueba, y usar nombres distintos. Comandos propuestos, no ejecutados:

```text
# Ejemplo conceptual; requiere un entorno aislado y credenciales propias
rabbitmqadmin publish exchange=<EXCHANGE_PRUEBA> routing_key=<CLAVE_PRUEBA> payload='{"vehicle_id":"TEST","temperature":9}'
```

### 7.4 Datos desconocidos que deben completarse

| Dato | Estado |
|---|---|
| IP real del servidor | DESCONOCIDO; solo se observó `192.168.0.108` como IP de este equipo. |
| Nombre/hostname del servidor | DESCONOCIDO. |
| Usuario y contraseña de RabbitMQ | DESCONOCIDOS; no hay configuración en el proyecto. |
| Si RabbitMQ se ejecutará en Docker o nativo | DESCONOCIDO. |
| Si el almacenamiento oficial es SQLite o la base de Spring | DESCONOCIDO; el código no lo define. |
| Si `cola.notificaciones` debe tener consumidor | DESCONOCIDO; actualmente no lo tiene. |
| IPs de las otras computadoras | DESCONOCIDAS. |

---

## 8. Evidencias resumidas

- Salida de `Get-NetTCPConnection`: `0.0.0.0:1883` escuchando con PID 5364 (`mosquitto.exe`).
- Salida de `Get-Service mosquitto`: Running, StartMode Automatic.
- Salida de `Test-NetConnection`: 1883 local y LAN `True`; 5672, 15672 y 8080 `False`.
- Salida de `mosquitto_sub`: sin mensajes en `flota/#` durante 3 segundos.
- Salida de `python -m pip show`: `paho-mqtt 2.2.0`; `pika` no encontrado.
- Salida de `python -c "import pika"`: `ModuleNotFoundError: No module named 'pika'`.
- Salida de `java -version`: Java 1.8.0_491; `javac -version`: 21.0.9; `JAVA_HOME` vacío.
- Salida de `mvn -version`: comando no reconocido.
- Salida de `docker info`: no se puede conectar al daemon; WSL `docker-desktop` detenido.
- Salida de `docker compose config`: configuración válida, advertencia por `version` obsoleta.
- `git status`: solo `?? tasks.md`.
- Inventario SHA-256 conservado en `C:\Users\Are\AppData\Local\Temp\opencode\ape6_review\inventory_before.txt`.
