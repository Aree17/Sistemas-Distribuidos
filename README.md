# Portafolio digital — Sistemas Distribuidos

Portafolio de las prácticas experimentales de **Sistemas Distribuidos** (sexto ciclo). Cada práctica está en su propia carpeta con un README que describe su objetivo, requisitos, instalación, ejecución, verificación y detención en **Linux Mint** y **Windows PowerShell**.

## Prácticas

### Unidad 1

| Práctica | Descripción | Tecnologías | Informe |
|---|---|---|---|
| [APE 1 — Análisis de arquitecturas](<Unidad 1/APE 1/README.md>) | Comparación de arquitecturas cliente-servidor, peer-to-peer, multicapa y microservicios. | Análisis documental | [PDF](<Unidad 1/APE 1/U1_Practica1.pdf>) |
| [APE 2 — Comunicación cliente-servidor con archivos](<Unidad 1/APE2/README.md>) | Cliente y servidor independientes que intercambian mensajes mediante archivos de texto. | Python | [PDF](<Unidad 1/APE2/U1_APE2_Informe.pdf>) |
| [APE 3 — Sincronización de procesos](<Unidad 1/APE3/README.md>) | Estacionamiento con semáforos, puente de dirección única y fábrica productor-consumidor. | Java, Spring Boot, Maven | [PDF](<Unidad 1/APE3/U1_APE3_Grupo2.pdf>) |
| [APE 4 — Gateway distribuido con agente de IA](<Unidad 1/APE4/README.md>) | Productor, procesador, agente de IA y workers TCP con respaldo round-robin. | Python, sockets IPC/TCP, Ollama/Open WebUI opcional | — |
| [APE 5 — Mensajería MQTT, RabbitMQ y SQLite](<Unidad 1/APE5/README.md>) | Sensores de flota publican telemetría por MQTT y un suscriptor la almacena en SQLite. | Python, Mosquitto, RabbitMQ, SQLite | — |
| [APE 6 — Monitoreo de flota con MQTT, RabbitMQ y Spring Boot](<Unidad 1/APE6/README.md>) | Puente MQTT-RabbitMQ, API REST de monitoreo, consumidores Java y suscriptor SQLite. | Python, Mosquitto, RabbitMQ, Spring Boot | — |

### Unidad 2

| Práctica | Descripción | Tecnologías | Informe |
|---|---|---|---|
| [APE 8 — Sincronización de relojes y evidencias de laboratorio](<Unidad 2/APE8/README.md>) | Práctica de relojes lógicos/físicos y recolección de evidencias en red local Linux. | Python, Bash, Docker/Linux, red local | — |
| [APE 9 — Exclusión mutua distribuida](<Unidad 2/APE9/README.md>) | Simulación de los algoritmos centralizado, Ricart-Agrawala y anillo de token, más inanición. | Python | [PDF](<Unidad 2/APE9/APE9_SistemasDistribuidos.pdf>) |
| [APE 10 — Algoritmo de elección de coordinador (Bully)](<Unidad 2/APE10/README.md>) | Simulación en Java del algoritmo Bully con cinco procesos y medición de mensajes. | Java | [PDF](<Unidad 2/APE10/U2_APE10_Ajila_Arelys.pdf>) |
| [APE 11 — Tolerancia a fallas bizantinas (BFT)](<Unidad 2/APE11/README.md>) | Clúster de coordinadores con Docker, votación BFT, detección de contradicciones y PowerShell. | Java 21, Spring Boot, Docker Compose, PowerShell | — |

El repositorio contiene las prácticas **APE 01–06 y APE 08–11**.

## Requisitos generales

| Herramienta | Uso en el portafolio |
|---|---|
| Git | Clonar y actualizar el repositorio. |
| Python 3.10 o superior con `venv` y `pip` | APE 2, APE 4, APE 5, APE 6, APE 8 y APE 9. |
| JDK 17 o superior | APE 3, APE 6 y APE 10. |
| JDK 21 | APE 11. |
| Maven 3.9 o superior | APE 3. APE 6 incluye su propio lanzador Maven (`mvnw`). |
| Docker Engine con Docker Compose v2 | APE 5, APE 6, APE 11 y las pruebas con contenedores. |
| PowerShell 7 (`pwsh`) | APE 11 en Linux y Windows. |
| Ollama con Open WebUI | Opcional en APE 4 para clasificación con IA; sin ese servicio se usa el respaldo local. |

## Preparación del entorno

### Linux Mint 22.3

1. Instala las herramientas base desde una terminal:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip \
  openjdk-17-jdk openjdk-21-jdk maven docker.io docker-compose-v2
```

2. Habilita Docker y permite usar el comando sin `sudo`:

```bash
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

Cierra la sesión de escritorio y vuelve a entrar para aplicar el grupo `docker`; después abre una terminal nueva y comprueba:

```bash
docker --version
docker compose version
python3 --version
java -version
mvn -version
```

3. Clona el repositorio:

```bash
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos"
```

PowerShell 7 se instala en la práctica APE 11; su README incluye el procedimiento para Linux Mint.

### Windows 11 (PowerShell)

1. Abre PowerShell y ejecuta:

```powershell
winget install --id Git.Git -e --source winget
winget install --id Python.Python.3.13 -e --source winget
winget install --id EclipseAdoptium.Temurin.21.JDK -e --source winget
winget install --id Docker.DockerDesktop -e --source winget
winget install --id Microsoft.PowerShell -e --source winget
```

2. Instala Maven 3.9.9 para las prácticas Java:

```powershell
Invoke-WebRequest "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.zip" -OutFile "$env:USERPROFILE\apache-maven-3.9.9-bin.zip"
Expand-Archive "$env:USERPROFILE\apache-maven-3.9.9-bin.zip" -DestinationPath "$env:USERPROFILE\apache-maven" -Force
$env:Path += ";$env:USERPROFILE\apache-maven\apache-maven-3.9.9\bin"
```

Para conservar Maven en futuras ventanas, agrega esa ruta a `Path` de usuario desde **Variables de entorno** o con:

```powershell
[Environment]::SetEnvironmentVariable("Path", $env:Path, "User")
```

3. Abre **Docker Desktop** y espera hasta que su estado sea **Engine running**. Cierra y abre una terminal nueva y verifica:

```powershell
git --version
python --version
java -version
mvn -version
docker --version
docker compose version
pwsh --version
```

4. Clona el repositorio y entra en la carpeta:

```powershell
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos"
```

## Ejecución de una práctica

Cada práctica se ejecuta desde su propia carpeta. Abre el README de la práctica para seguir sus pasos completos.

### Linux Mint

```bash
cd "Sistemas-Distribuidos/Unidad 1/APE2"
less README.md
```

Sustituye `Unidad 1/APE2` por la carpeta de la práctica que quieras ejecutar. `less` se cierra con `q`.

### Windows PowerShell

```powershell
cd "Sistemas-Distribuidos\Unidad 1\APE2"
Get-Content README.md
```

Sustituye `Unidad 1\\APE2` por la carpeta correspondiente. Lee y ejecuta los bloques de la sección **Windows** del README de esa práctica.

### Recursos compartidos entre prácticas

Varias prácticas usan los mismos puertos locales. Ejecuta una práctica a la vez y detén sus procesos o contenedores antes de iniciar otra:

| Recurso | Puerto(s) | Prácticas |
|---|---|---|
| MQTT | 1883, 9001 | APE 5, APE 6 |
| RabbitMQ | 5672, 15672 | APE 5, APE 6 |
| Aplicaciones Spring Boot / frontend | 8080 | APE 3, APE 6 |
| Aplicación Spring Boot | 8081, 8082 | APE 3 (Estacionamiento, Puente) |
| Gateway TCP | 6000 | APE 4 (`gateway.py`) |
| Workers TCP | 7001, 7002 | APE 4 |
| Clúster de coordinadores | 8091–8097 | APE 11 |

Para detener un proceso interactivo usa `Ctrl+C`. Para detener contenedores, ejecuta el comando `docker compose down` indicado en el README de la práctica correspondiente.
