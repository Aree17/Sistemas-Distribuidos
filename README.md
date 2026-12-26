# Portafolio digital — Sistemas Distribuidos

Portafolio de actividades y proyectos experimentales desarrollados en la asignatura **Sistemas Distribuidos** (sexto ciclo). Cada práctica está en su propia carpeta, con un README que explica en qué se basa, cómo instalarla y cómo ejecutarla en **Linux y Windows**.

## Índice

- [Prácticas](#prácticas)
- [Preparación](#preparación)
- [Ejecución rápida](#ejecución-rápida)
  - [Prácticas de la Unidad 1](#prácticas-de-la-unidad-1)
  - [Prácticas de la Unidad 2](#prácticas-de-la-unidad-2)
- [Problemas frecuentes](#problemas-frecuentes)

## Prácticas

Haz clic en el nombre para abrir la documentación completa.

### Unidad 1

| Práctica | Descripción | Tecnologías | Informe |
|---|---|---|---|
| [APE 1 — Análisis de arquitecturas](<Unidad 1/APE 1/README.md>) | Compara cliente-servidor, peer-to-peer, multicapa y microservicios. | Investigación, sin código | [PDF](<Unidad 1/APE 1/U1_Practica1.pdf>) |
| [APE 2 — Comunicación cliente-servidor con archivos](<Unidad 1/APE2/README.md>) | Un cliente y un servidor se comunican mediante dos archivos de texto. | Python | [PDF](<Unidad 1/APE2/U1_APE2_Informe.pdf>) |
| [APE 3 — Sincronización de procesos](<Unidad 1/APE3/README.md>) | Tres simulaciones con hilos: [estacionamiento](<Unidad 1/APE3/Estacionamiento/README.md>), [fábrica](<Unidad 1/APE3/Producto-Consumidor/README.md>) y [puente](<Unidad 1/APE3/Puente/README.md>). | Java, Spring Boot | [PDF](<Unidad 1/APE3/U1_APE3_Grupo2.pdf>) |
| [APE 4 — Gateway distribuido con agente de IA](<Unidad 1/APE4/README.md>) | Reparte pedidos entre workers según la clasificación de un modelo de IA opcional. | Python, sockets TCP | — |
| [APE 5 — Mensajería MQTT, RabbitMQ y SQLite](<Unidad 1/APE5/README.md>) | Simula vehículos que publican telemetría y la guarda en una base de datos. | Python, MQTT, Docker | — |
| [APE 6 — Monitoreo de flota](<Unidad 1/APE6/README.md>) | Amplía la APE 5 con un puente a RabbitMQ y una API. | Python, RabbitMQ, Spring Boot, Docker | — |

### Unidad 2

| Práctica | Descripción | Tecnologías | Informe |
|---|---|---|---|
| [APE 9 — Exclusión mutua distribuida](<Unidad 2/APE9/README.md>) | Compara los algoritmos centralizado, Ricart y Agrawala, y anillo de token. | Python | [PDF](<Unidad 2/APE9/APE9_SistemasDistribuidos.pdf>) |
| [APE 10 — Algoritmo Bully](<Unidad 2/APE10/README.md>) | Elige un nuevo coordinador cuando falla el actual. | Java | [PDF](<Unidad 2/APE10/U2_APE10_Ajila_Arelys.pdf>) |
| [APE 11 — Tolerancia a fallas bizantinas](<Unidad 2/APE11/README.md>) | Busca consenso entre nodos cuando algunos envían votos contradictorios. | Java, Docker, PowerShell | — |

## Preparación

### 1. Herramientas que necesita cada práctica

No hace falta instalar todo, solo lo que usa la práctica que quieras ejecutar.

| Herramienta | Prácticas |
|---|---|
| Git | Todas, para descargar el repositorio |
| Python 3.8 o superior | APE 2, 4, 5, 6 y 9 |
| JDK 17 o superior | APE 3, 6 y 10 |
| Maven 3.6.3 o superior | APE 3 |
| Docker con Compose | APE 5, 6 y 11; opcional en la fábrica de la APE 3 |
| PowerShell | APE 11, también en Linux |

### 2. Instalación en Linux

En Ubuntu, omite los paquetes que no necesites:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv openjdk-17-jdk maven docker.io docker-compose-v2
sudo snap install powershell --classic
```

Si tu versión no ofrece `openjdk-17-jdk`, instala `openjdk-21-jdk`. En otras distribuciones, usa la [guía oficial de Docker](https://docs.docker.com/engine/install/) y su gestor de paquetes para lo demás.

Para usar Docker sin `sudo`, ejecuta esto y después cierra la sesión y vuelve a entrar:

```bash
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
```

### 3. Instalación en Windows

En PowerShell, omite las líneas que no necesites:

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.13 -e
winget install --id EclipseAdoptium.Temurin.21.JDK -e
winget install --id Docker.DockerDesktop -e
```

Maven se instala aparte, con los pasos del [README de la APE 3](<Unidad 1/APE3/README.md#windows>). Antes de usar Docker, abre Docker Desktop y espera a que indique "Engine running".

Al terminar, cierra PowerShell y abre una ventana nueva.

### 4. Descargar el repositorio

En ambos sistemas:

```bash
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd Sistemas-Distribuidos
```

## Ejecución rápida

Los comandos parten de la carpeta `Sistemas-Distribuidos`. Las rutas llevan comillas porque tienen espacios. Cuando se indican varias terminales, abre cada una en la carpeta de la práctica.

### Prácticas de la Unidad 1

#### [APE 1](<Unidad 1/APE 1/README.md>)

No tiene código; solo se abre el documento.

**Linux**

```bash
xdg-open "Unidad 1/APE 1/U1_Practica1.pdf"
```

**Windows**

```powershell
Invoke-Item "Unidad 1/APE 1/U1_Practica1.pdf"
```

#### [APE 2](<Unidad 1/APE2/README.md>)

Ejecuta el servidor en una terminal y el cliente en otra.

**Linux**

```bash
cd "Unidad 1/APE2"
python3 servidor/servidor.py   # terminal 1
python3 cliente/cliente.py     # terminal 2
```

**Windows**

```powershell
cd "Unidad 1/APE2"
python servidor/servidor.py   # terminal 1
python cliente/cliente.py     # terminal 2
```

#### [APE 3](<Unidad 1/APE3/README.md>)

Cada proyecto se inicia por separado. Este ejemplo usa el estacionamiento.

**Linux**

```bash
cd "Unidad 1/APE3/Estacionamiento"
mvn spring-boot:run -Dmaven.test.skip=true   # terminal 1
xdg-open src/frontend/index.html             # terminal 2
```

**Windows**

```powershell
cd "Unidad 1/APE3/Estacionamiento"
mvn spring-boot:run "-Dmaven.test.skip=true"   # terminal 1
Invoke-Item src/frontend/index.html            # terminal 2
```

El puente se inicia igual desde `Unidad 1/APE3/Puente`. La fábrica se inicia con `mvn spring-boot:run` desde `Unidad 1/APE3/Producto-Consumidor` y se abre en <http://localhost:8080>.

#### [APE 4](<Unidad 1/APE4/README.md>)

Los dos workers van en terminales separadas. La IA es opcional.

**Linux**

```bash
cd "Unidad 1/APE4"
python3 -m venv .venv
source .venv/bin/activate      # en cada terminal
pip install requests python-dotenv
python3 worker.py 7001         # terminal 1
python3 worker.py 7002         # terminal 2
python3 main.py                # terminal 3
```

**Windows**

```powershell
cd "Unidad 1/APE4"
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass   # en cada terminal
.venv/Scripts/Activate.ps1    # en cada terminal
pip install requests python-dotenv
python worker.py 7001         # terminal 1
python worker.py 7002         # terminal 2
python main.py                # terminal 3
```

#### [APE 5](<Unidad 1/APE5/README.md>)

No la ejecutes a la vez que la APE 6, porque usan los mismos puertos.

**Linux**

```bash
cd "Unidad 1/APE5"
sudo docker compose up -d
python3 -m venv venv
source venv/bin/activate       # en cada terminal
pip install "paho-mqtt>=2.0"
python3 suscriptor_sqlite.py   # terminal 1
python3 sensor_simulador.py    # terminal 2
```

**Windows**

```powershell
cd "Unidad 1/APE5"
docker compose up -d
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass   # en cada terminal
venv/Scripts/Activate.ps1     # en cada terminal
pip install "paho-mqtt>=2.0"
python suscriptor_sqlite.py   # terminal 1
python sensor_simulador.py    # terminal 2
```

Para apagar los brokers: `docker compose down` (en Linux, con `sudo`).

#### [APE 6](<Unidad 1/APE6/README.md>)

Respeta el orden: brokers, Spring Boot, puente y sensores.

**Linux**

```bash
cd "Unidad 1/APE6"
sudo docker compose up -d
python3 -m venv .venv
source .venv/bin/activate         # en las terminales de Python
pip install "paho-mqtt==2.2.0" pika
(cd fleet-monitor && cp mvnw.txt mvnw && chmod +x mvnw && ./mvnw spring-boot:run)   # terminal 1
python3 mqtt_rabbitmq_bridge.py   # terminal 2
python3 sensor_simulador.py       # terminal 3
```

**Windows**

```powershell
cd "Unidad 1/APE6"
docker compose up -d
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass   # en las terminales de Python
.venv/Scripts/Activate.ps1       # en las terminales de Python
pip install "paho-mqtt==2.2.0" pika
cd fleet-monitor; ./mvnw.cmd spring-boot:run   # terminal 1
python mqtt_rabbitmq_bridge.py   # terminal 2
python sensor_simulador.py       # terminal 3
```

La API queda en <http://localhost:8080/api/fleet/status>. Para apagar los brokers: `docker compose down` (en Linux, con `sudo`).

### Prácticas de la Unidad 2

#### [APE 9](<Unidad 2/APE9/README.md>)

Sin parámetros, el programa muestra un menú.

**Linux**

```bash
cd "Unidad 2/APE9"
python3 algoritmos_exclusion.py --algoritmo todos
```

**Windows**

```powershell
cd "Unidad 2/APE9"
python algoritmos_exclusion.py --algoritmo todos
```

#### [APE 10](<Unidad 2/APE10/README.md>)

Se compila en la carpeta `out` y termina solo.

**Linux**

```bash
cd "Unidad 2/APE10"
chmod +x run.sh
./run.sh
```

**Windows**

```powershell
cd "Unidad 2/APE10"
New-Item -ItemType Directory -Force out
javac -encoding UTF-8 -d out *.java
java -cp out PracticaBully
```

#### [APE 11](<Unidad 2/APE11/README.md>)

La primera ejecución tarda unos minutos, porque construye la imagen. En Linux, los scripts se ejecutan dentro de `pwsh`.

**Linux**

```bash
cd "Unidad 2/APE11/proyecto"
pwsh
./scripts/bft/run-bft.ps1 -N 4 -HonestPattern AllSI -RoundId DEMO-1 -StartCluster
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1 -HonestPattern AllSI -RoundId DEMO-2
```

**Windows**

```powershell
cd "Unidad 2/APE11/proyecto"
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
./scripts/bft/run-bft.ps1 -N 4 -HonestPattern AllSI -RoundId DEMO-1 -StartCluster
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1 -HonestPattern AllSI -RoundId DEMO-2
```

Para apagar los contenedores, en ambos sistemas:

```powershell
docker compose -p ape11-bft --profile seven -f distributed/coordinator-cluster.yml -f ape11-network.yml down
```

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| No se reconoce `python`, `java`, `mvn` o `docker` | Instala la herramienta y abre una terminal nueva. En Linux, el comando de Python es `python3`. |
| Windows: la ejecución de scripts está deshabilitada | Ejecuta `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` en esa ventana. |
| Linux: `Permission denied` al ejecutar `./run.sh` o `./mvnw` | Ejecuta `chmod +x` seguido del nombre del archivo. |
| Linux: `permission denied` al usar Docker | Usa `sudo` o agrega tu usuario al grupo `docker` y vuelve a iniciar sesión. |
| Docker no responde | Windows: abre Docker Desktop. Linux: `sudo systemctl start docker`. |
| `ModuleNotFoundError` | Activa el entorno virtual e instala las librerías de la práctica. |
| El puerto está en uso | Detén el otro programa. El estacionamiento, la fábrica y la APE 6 usan el 8080; las APE 5 y 6 comparten los puertos de los brokers. |
| `Connection refused` en MQTT o RabbitMQ | Revisa `docker compose ps` y espera unos segundos a que inicien los brokers. |
| La ruta no se encuentra | Escríbela entre comillas: `cd "Unidad 1/APE2"`. |

Cada README incluye los problemas propios de su práctica.

---

**Portafolio de:** Arelys Ajila · **Asignatura:** Sistemas Distribuidos · **Ciclo:** Sexto
