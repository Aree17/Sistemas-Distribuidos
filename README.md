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
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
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
| **Maven** | APE3 (APE6 incluye su propio wrapper) | 3.6.3 o superior | `mvn -version` |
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

- **Ruta:** [`Unidad 1/APE3`](<Unidad 1/APE3/>)
- **Instalación y ejecución:** [`README.md`](<Unidad 1/APE3/README.md>)
- **Informe:** [`U1_APE3_Grupo2.pdf`](<Unidad 1/APE3/U1_APE3_Grupo2.pdf>)
- **Tecnologías:** Java 17, Spring Boot, HTML/CSS/JavaScript y Docker (opcional).

| Proyecto | Qué hace | Puerto |
|---|---|---|
| [Estacionamiento](<Unidad 1/APE3/Estacionamiento/README.md>) | 10 vehículos compiten por 4 espacios controlados con un semáforo contador. | 8080 |
| [Producto-Consumidor](<Unidad 1/APE3/Producto-Consumidor/README.md>) | Una fábrica coordina productores y consumidores con un almacén de 5 piezas. | 8080 |
| [Puente](<Unidad 1/APE3/Puente/README.md>) | Un puente permite el paso en una sola dirección a la vez. | 8082 |

---

## APE 4 — Gateway distribuido con agente de IA

- **Ruta:** [`Unidad 1/APE4`](<Unidad 1/APE4/>)
- **Instalación y ejecución:** [`README.md`](<Unidad 1/APE4/README.md>)
- **Tecnologías:** Python, sockets TCP, `multiprocessing` y un modelo de IA opcional.
- **Puertos:** workers en `7001` y `7002`; gateway alternativo en `6000`.

**Qué hace:** un servidor central genera pedidos, los valida y consulta a un agente de IA para decidir a qué worker enviarlos. Si la IA no responde, usa un worker de respaldo.

---

## APE 5 — Mensajería MQTT, RabbitMQ y SQLite

- **Ruta:** [`Unidad 1/APE5`](<Unidad 1/APE5/>)
- **Instalación y ejecución:** [`README.md`](<Unidad 1/APE5/README.md>)
- **Tecnologías:** Python, MQTT (Mosquitto), SQLite y Docker.
- **Puertos:** MQTT `1883`; RabbitMQ `5672` y `15672`.

**Qué hace:** simula vehículos que publican GPS, temperatura y combustible por MQTT. Un suscriptor guarda los datos en SQLite y muestra alertas. RabbitMQ se inicia con Docker, pero los scripts todavía no lo usan. Los simuladores requieren los ajustes indicados en su README.

---

## APE 6 — Monitoreo de flota con MQTT, RabbitMQ y Spring Boot

- **Ruta:** [`Unidad 1/APE6`](<Unidad 1/APE6/>)
- **Instalación y ejecución:** [`README.md`](<Unidad 1/APE6/README.md>)
- **Documentación adicional:** [`documentacion.md`](<Unidad 1/APE6/documentacion.md>) y [`explicacion_practica.md`](<Unidad 1/APE6/explicacion_practica.md>)
- **Tecnologías:** Python, MQTT, RabbitMQ, Spring Boot, SQLite y Docker.
- **Puertos:** MQTT `1883`, RabbitMQ `5672` y `15672`, API `8080`.

**Qué hace:** amplía la APE 5 con un puente que envía los mensajes de MQTT a RabbitMQ. Una aplicación Spring Boot los consume, registra las alertas y ofrece una API REST con datos de ejemplo.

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
