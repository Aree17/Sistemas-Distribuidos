# Documentación consolidada — Revisión de la práctica 006 (APE6)

## 1. Resumen ejecutivo

Se revisó la copia del proyecto de mensajería distribuida MQTT + RabbitMQ/Spring Boot sin modificar código, configuración, dependencias, red, puertos, credenciales, Docker ni bases de datos.

**Resultado:** el sistema completo **no pudo verificarse**. Se observó funcionamiento parcial del broker MQTT local y de las dependencias Python, pero el recorrido sensores → MQTT → puente → RabbitMQ → consumidores → almacenamiento/API está bloqueado y, por código, incompleto en almacenamiento y API.

Documentos detallados generados:

- `Unidad 1/APE6/revision_funcionamiento.md`
- `Unidad 1/APE6/explicacion_practica.md`

---

## 2. Inventario y estado inicial

- **Raíz revisada:** `C:\Users\Are\Desktop\Sistemas-Distribuidos\Unidad 1\APE6`.
- **Repositorio Git:** `C:\Users\Are\Desktop\Sistemas-Distribuidos`.
- **Commit observado:** `b8a881fcd408b3ceb783990b5aac600d4f70c0aa` (`Practica Completa`).
- **Estado inicial de Git:** solo `?? tasks.md`; el resto del proyecto sin cambios.
- **Archivos originales inventariados:** 21, con huellas SHA-256 conservadas en:
  `C:\Users\Are\AppData\Local\Temp\opencode\ape6_review\inventory_before.txt`.

Componentes encontrados:

| Componente | Archivo(s) |
|---|---|
| Simulador de sensores | `sensor_simulador.py` |
| Suscriptor MQTT con SQLite | `mqtt_subscriber.py` |
| Puente MQTT → RabbitMQ | `mqtt_rabbitmq_bridge.py` |
| Configuración Docker | `docker-compose.yml` |
| Configuración Mosquitto | `mosquitto/config/mosquitto.conf` |
| Microservicio Spring Boot | `fleet-monitor/` |
| Configuración AMQP | `fleet-monitor/src/main/java/com/fleet/monitor/config/RabbitMQConfig.java` |
| Consumidores | `.../consumer/GpsConsumer.java`, `.../consumer/AlertConsumer.java` |
| API REST | `.../controller/FleetController.java` |
| Modelo | `.../model/GpsMessage.java` |

No se encontraron README propio del APE6, `.env`, `.gitignore` real, `requirements.txt`, entorno virtual copiado, frontend, entidades JPA, repositorios, migraciones ni configuración de IP del servidor.

---

## 3. Arquitectura real

| Origen | Destino | Protocolo | Host configurado | Puerto | Finalidad |
|---|---|---|---|---|---|
| Simulador | Mosquitto | MQTT | `localhost` | 1883 | Publicar telemetría simulada. |
| Suscriptor SQLite | Mosquitto | MQTT | `localhost` | 1883 | Guardar telemetría en SQLite local. |
| Puente | Mosquitto | MQTT | `localhost` | 1883 | Recibir `flota/#`. |
| Puente | RabbitMQ | AMQP | `localhost` | 5672 | Publicar en colas. |
| Spring Boot | RabbitMQ | AMQP | Valor por defecto (`localhost`) | 5672 | Consumir colas. |
| Navegador | API Spring | HTTP | Sin configurar | 8080 | Consultar endpoints con datos fijos. |

Flujo real:

1. `sensor_simulador.py` publica en `flota/{vehiculo}/gps`, `.../temperatura` y `.../combustible`.
2. `mqtt_subscriber.py` recibe y guarda en `telemetria.db` (camino paralelo).
3. `mqtt_rabbitmq_bridge.py` recibe `flota/#` y publica en RabbitMQ usando el **exchange por defecto** (`exchange=""`) con routing key igual al nombre de la cola.
4. `GpsConsumer` consume `cola.gps.telemetria` y solo registra en log.
5. `AlertConsumer` consume temperatura/combustible, registra y reenvía a `cola.notificaciones`.
6. `cola.notificaciones` no tiene consumidor.
7. `FleetController` devuelve datos fijos; no consulta RabbitMQ, SQLite ni H2.

**Adaptación por IP:** está descrita en el objetivo, pero no implementada. Los tres scripts usan `localhost` y Spring no declara el host del broker. La única IP LAN observada es `192.168.0.108`, no confirmada como servidor.

---

## 4. Entorno y conectividad observados

| Comprobación | Resultado | Estado |
|---|---|---|
| Sistema operativo | Windows 11 Home 10.0.26200, 64 bits | VERIFICADO |
| `java -version` | Java 1.8.0_491 | FALLÓ para Java 17 |
| `javac -version` | 21.0.9 | VERIFICADO |
| `JAVA_HOME` | Vacío | FALLÓ |
| Maven | No instalado | FALLÓ |
| Python por defecto | 3.13.13 | VERIFICADO |
| Python alternativo | 3.14.4 | VERIFICADO |
| `paho-mqtt` | 2.2.0 en Python 3.13 | VERIFICADO |
| `pika` | Ausente | FALLÓ |
| Docker CLI / Compose | 29.6.2 / 5.3.1 | VERIFICADO |
| Daemon Docker | No disponible; WSL `docker-desktop` detenido | FALLÓ |
| Mosquitto nativo | Activo, `0.0.0.0:1883`, cliente 2.1.2 | VERIFICADO |
| RabbitMQ | Sin servicio; 5672 y 15672 cerrados | FALLÓ |
| API Spring | 8080 cerrado | FALLÓ |
| MQTT local 127.0.0.1:1883 | Accesible | VERIFICADO |
| MQTT LAN 192.168.0.108:1883 | Accesible | VERIFICADO |
| Suscripción `flota/#` | Sin mensajes en 3 s | VERIFICADO |
| Compose `config` | Válido; advertencia por `version` obsoleta | VERIFICADO |

No se probó desde otras computadoras. No se confirmó la IP del servidor ni la topología completa de la red.

---

## 5. Validación de la implementación

### 5.1 Exchange, colas y bindings

| Elemento | Tipo/durabilidad | Uso real |
|---|---|---|
| `exchange.fleet` | Direct, durable | Declarado; **no usado por el puente**. |
| `cola.gps.telemetria` | Durable | Productor: puente; consumidor: `GpsConsumer`. |
| `cola.alertas.temperatura` | Durable | Productor: puente si `temperature > 4`; consumidor: `AlertConsumer`. |
| `cola.combustible.nivel` | Durable | Productor: puente si `fuel_level < 20`; consumidor: `AlertConsumer`. |
| `cola.notificaciones` | Durable | Productor: `AlertConsumer`; **sin consumidor**. |
| `gps.routing` | Routing key | Binding declarado; no usado. |
| `temp.alert` | Routing key | Binding declarado; no usado. |
| `fuel.routing` | Routing key | Binding declarado; no usado. |

El puente publica al exchange por defecto con routing key igual al nombre de la cola. Por eso las colas reciben mensajes, pero `exchange.fleet` y sus bindings quedan sin participación.

### 5.2 GPS y almacenamiento

- `GpsConsumer.java:13-20` recibe `cola.gps.telemetria` y solo hace `log.info`.
- No hay entidad `@Entity`, repositorio, `save(...)`, datasource ni migraciones.
- `GpsMessage.java` no se usa y declara `laptopOrigen`, campo que el simulador no envía.
- `mqtt_subscriber.py` sí guarda en SQLite local, pero no alimenta la API ni Spring.
- Conclusión: **el almacenamiento del microservicio no está implementado**; SQLite es un camino paralelo.

### 5.3 Alertas y notificaciones

- Temperatura > 4 °C → `TEMP_ALERT` → `cola.alertas.temperatura`.
- Combustible < 20 % → `FUEL_LOW` → `cola.combustible.nivel`.
- `AlertConsumer` reenvía ambas a `cola.notificaciones`.
- No hay consumidor final de notificaciones; los mensajes se acumulan.

### 5.4 API

| Ruta | Respuesta real | ¿Datos persistidos? |
|---|---|---|
| `GET /api/fleet/status` | `totalVehicles=3`, `activeAlerts=2`, `timestamp` actual | No; valores fijos. |
| `GET /api/fleet/vehicle/{id}/telemetria` | Lista con `"Datos de telemetria para <id>"` | No; valor fijo. |

No se ejecutaron porque el servicio no estaba activo.

### 5.5 Compilación y pruebas

| Prueba | Resultado | Estado |
|---|---|---|
| Sintaxis Python (`py_compile`) en copia temporal | Correcta | VERIFICADO |
| Importación de `sensor_simulador` y `mqtt_subscriber` | Correcta | VERIFICADO |
| Importación de `pika` | `ModuleNotFoundError` | FALLÓ |
| Compilación Maven | No ejecutada: sin Maven, sin distribución del wrapper y sin dependencias en caché | NO EJECUTADO |
| `contextLoads` | No ejecutada por la misma causa | NO EJECUTADO |
| Endpoints HTTP | No ejecutados: servicio apagado | NO EJECUTADO |
| Recorrido completo | No ejecutado: faltan `pika`, RabbitMQ y API; sin entorno aislado | NO EJECUTADO |

---

## 6. Problemas y bloqueos principales

### 6.1 Código/dependencias

| ID | Ubicación | Causa | Solución sugerida (no aplicada) |
|---|---|---|---|
| P1 | `mqtt_rabbitmq_bridge.py:3` | `pika` no instalado; el puente no arranca | Instalar `pika` en un entorno virtual. |
| P2 | `GpsConsumer.java:14-20` | Solo registra; no guarda | Implementar entidad/repositorio/persistencia. |
| P3 | `FleetController.java:11-25` | Datos fijos | Conectar API a datos reales. |
| P4 | `mqtt_rabbitmq_bridge.py:30-61` | Usa exchange por defecto, no `exchange.fleet` | Publicar al exchange con routing keys o documentar el uso actual. |
| P5 | `AlertConsumer.java:22,28` | `cola.notificaciones` sin consumidor | Definir consumidor o retención. |
| P6 | `GpsConsumer.java:16`, `GpsMessage.java` | `laptop_origen` no se produce | Añadirlo en el productor o eliminar la expectativa. |
| P7 | `mqtt_subscriber.py` | SQLite local no integrado con Spring/API | Definir el almacenamiento oficial. |

### 6.2 Traslado entre computadoras

| ID | Ubicación | Causa | Solución sugerida (no aplicada) |
|---|---|---|---|
| T1 | Los tres scripts Python | `localhost` fijo | Externalizar host/puerto y usar la IP del servidor. |
| T2 | `application.properties` | Sin `spring.rabbitmq.host`; usa `localhost` por defecto | Configurar el host del servidor. |
| T3 | Entorno | Maven ausente; wrapper requiere descarga | Usar Maven/wrapper con JDK 17+ y conectividad. |
| T4 | Entorno | RabbitMQ no activo | Levantar RabbitMQ en el servidor. |
| T5 | Entorno | Daemon Docker no disponible | Iniciar Docker Desktop/WSL o usar servicios nativos. |
| T6 | `docker-compose.yml` + Mosquitto nativo | Conflicto por el puerto 1883 | Usar un solo broker o cambiar el puerto publicado. |
| T7 | Configuración Mosquitto | El servicio nativo no usa el archivo del proyecto | Alinear la configuración activa si se requiere persistencia. |
| T8 | `docker-compose.yml` | `version` obsoleta y sin volumen para RabbitMQ | Actualizar y añadir volumen si se requiere persistencia. |
| T9 | `docker-compose.yml:9` | Puerto 9001 publicado sin listener WebSocket | Añadir listener o retirar la publicación. |

### 6.3 Limitaciones de acceso

- No se dispone de las otras computadoras ni del servidor para probar la conexión por IP.
- No se conoce la IP real del servidor.
- No hay entorno de prueba aislado para publicar/consumir con efectos.
- No se instaló ni arrancó nada; no se modificaron bases de datos ni colas.
- No se muestran contraseñas, tokens ni contenido de secretos.

---

## 7. Conclusión

**No pudo verificarse el funcionamiento integral del sistema en esta computadora.**

- **Funciona parcialmente:** Mosquitto nativo activo y accesible; scripts Python con sintaxis válida; `paho-mqtt` disponible.
- **Bloqueado:** falta `pika`; RabbitMQ no está activo; API apagada; sin Maven/JDK 17 en PATH; daemon Docker no disponible.
- **Código incompleto:** GPS no se almacena; API con datos fijos; exchange/bindings declarados sin uso; notificaciones sin consumidor; `laptop_origen` no producido.
- **Traslado incompleto:** `localhost` fijo, sin IP del servidor, sin credenciales/configuración y con posible conflicto de puerto 1883.

La copia **no está lista para ejecutarse tal cual como sistema distribuido entre computadoras**. El broker MQTT local sí funciona, pero el recorrido completo no está verificado ni completo en almacenamiento y API.

---

## 8. Pruebas pendientes y comandos propuestos

> Comandos propuestos, no ejecutados sobre el entorno original. Sustituir `<IP_SERVIDOR>`, `<RUTA_JAVA>`, `<RUTA_PROYECTO>`, `<USUARIO>` y `<CLAVE>` por los valores reales. No registrar contraseñas.

### 8.1 Servidor

```powershell
Test-NetConnection <IP_SERVIDOR> -Port 5672
Test-NetConnection <IP_SERVIDOR> -Port 15672
docker compose up -d rabbitmq
docker compose ps
```

Consola RabbitMQ: `http://<IP_SERVIDOR>:15672` → revisar `exchange.fleet`, las cuatro colas y los bindings.

Compilación y arranque:

```powershell
$env:JAVA_HOME = "<RUTA_JAVA_17_O_21>"
cd <RUTA_PROYECTO>\fleet-monitor
.\mvnw.cmd -B test
.\mvnw.cmd -B spring-boot:run
```

Consultas seguras:

```powershell
Invoke-RestMethod http://<IP_SERVIDOR>:8080/api/fleet/status
Invoke-RestMethod http://<IP_SERVIDOR>:8080/api/fleet/vehicle/VH-001/telemetria
```

### 8.2 Cliente

```powershell
Test-NetConnection <IP_SERVIDOR> -Port 1883
Test-NetConnection <IP_SERVIDOR> -Port 5672
```

En una copia temporal, no en el original:

```powershell
python -m venv <RUTA_TEMPORAL>\venv
<RUTA_TEMPORAL>\venv\Scripts\Activate.ps1
python -m pip install paho-mqtt pika
python mqtt_rabbitmq_bridge.py
```

En otra terminal:

```powershell
python sensor_simulador.py
```

Observación MQTT de solo lectura:

```powershell
mosquitto_sub -h <IP_SERVIDOR> -t "flota/#" -v
```

### 8.3 Pruebas con efectos

Solo en un entorno aislado, con vhost/colas de prueba y credenciales propias. No publicar ni consumir sobre las colas reales del sistema.

### 8.4 Datos desconocidos

| Dato | Estado |
|---|---|
| IP real del servidor | DESCONOCIDO; `192.168.0.108` es la IP LAN de este equipo, no confirmada como servidor. |
| Hostname del servidor | DESCONOCIDO. |
| Credenciales RabbitMQ | DESCONOCIDAS; no configuradas en el proyecto. |
| RabbitMQ en Docker o nativo | DESCONOCIDO. |
| Almacenamiento oficial (SQLite o Spring) | DESCONOCIDO. |
| Consumidor de `cola.notificaciones` | DESCONOCIDO; no existe en el código. |
| IPs de otras computadoras | DESCONOCIDAS. |

---

## 9. Verificación final de integridad

Se comparó el inventario SHA-256 inicial con el estado final, excluyendo únicamente los documentos nuevos generados.

- **Archivos originales comparados:** 21.
- **Diferencias en archivos originales:** ninguna.
- **Resultado:** `SIN DIFERENCIAS: los archivos originales no cambiaron.`
- **Estado final de Git:**

```text
?? documentacion.md
?? explicacion_practica.md
?? revision_funcionamiento.md
?? tasks.md
```

No se modificó `tasks.md`, no se hicieron commits, resets ni limpiezas y no se restauraron cambios ajenos.

---

## 10. Entregables

| Documento | Ruta | Contenido |
|---|---|---|
| Revisión de funcionamiento | `Unidad 1/APE6/revision_funcionamiento.md` | Inventario, arquitectura, tabla de verificaciones, problemas, conclusión y pruebas pendientes. |
| Explicación de la práctica | `Unidad 1/APE6/explicacion_practica.md` | Explicación académica paso a paso, topología, componentes, actividades 5-8, adaptaciones, evidencias y preguntas de control. |
| Documento consolidado | `Unidad 1/APE6/documentacion.md` | Este resumen con estado final, bloqueos y entregables. |

No se corrigieron ni completaron funcionalidades. La revisión autoriza diagnosticar y explicar, no modificar el proyecto.
