# APE 11 — Tolerancia a fallas bizantinas (BFT)

[← Volver al portafolio](../../README.md)

## 1. Descripción

Simulación de consenso con nodos bizantinos sobre el clúster de coordinadores del proyecto **Sistema de Votación en Tiempo Real**. Cada nodo es un contenedor Docker independiente (Spring Boot, Java 21) y se comunica con los demás por HTTP real. El coordinador se elige con el algoritmo **Bully** y calcula la decisión de cada ronda.

La práctica permite:

- Ejecutar votaciones **SI/NO** sobre la propuesta `Aprobar Transacción` con mayoría estricta.
- Configurar **nodos bizantinos** (0, 1 o 2) que envían votos contradictorios: `SI` a unos nodos y `NO` a otros en la misma ronda.
- Detectar esas contradicciones comparando lo que recibió cada nodo.
- Comparar la **mayoría simple** con un **modo reforzado** que excluye a los emisores contradictorios.
- Ejecutar escenarios con **N=4** y **N=7** nodos y comprobar la condición **N ≥ 3f + 1**.

## 2. Cómo funciona

### Elección de coordinador

Cada nodo ejecuta el algoritmo Bully con su ID numérico (`1..N`). El nodo activo con el ID más alto se convierte en coordinador y los demás conocen su identidad. Antes de cada ronda, `run-bft.ps1` espera a que todos los nodos coincidan en el coordinador y verifica que el clúster esté estable.

### Votación y detección de contradicciones

1. Cada nodo emite su voto (`SI` o `NO`) a todos los participantes.
2. El nodo bizantino, si existe, envía un voto distinto según el destinatario.
3. Los receptores registran y validan los votos recibidos.
4. El coordinador compara las vistas y marca como contradictorios a los emisores que enviaron votos diferentes.
5. Se calculan dos resultados:

| Modo | Regla |
|---|---|
| **Simple (`q`)** | Mayoría estricta sobre todos los votos recibidos por el coordinador: `q = floor(N/2) + 1`. |
| **Reforzado (`Q`)** | Excluye emisores contradictorios y exige el umbral `Q = floor((N+F)/2) + 1`, con `F = floor((N-1)/3)`. |

Las decisiones posibles son `APROBADA`, `RECHAZADA` o `SIN_CONSENSO` (ninguna opción alcanza el umbral). La condición **N ≥ 3f + 1** relaciona el total de nodos con la cantidad real de nodos bizantinos `f`.

### Escenarios de la matriz

| Escenario | N | Bizantinos | N ≥ 3f+1 | q simple | Q reforzado |
|---|---:|---|---|---:|---:|
| S01 | 4 | — | Sí | 3 | 3 |
| S02 | 4 | 1 | Sí | 3 | 3 |
| S03 | 4 | 1, 2 | No | 3 | 3 |
| S04 | 7 | — | Sí | 4 | 5 |
| S05 | 7 | 1 | Sí | 4 | 5 |
| S06 | 7 | 1, 2 | Sí | 4 | 5 |

## 3. Requisitos

| Requisito | Linux Mint 22.3 | Windows 11 |
|---|---|---|
| Docker | `docker.io` y `docker-compose-v2` | Docker Desktop con Docker Compose v2 |
| PowerShell | PowerShell 7 (`pwsh`) | PowerShell 7 (`pwsh`) |
| Git | `git` | `git` |
| Puertos | `8091` a `8097` libres | `8091` a `8097` libres |
| Recursos | Conexión a Internet para construir la imagen y descargar dependencias | Igual |

- El clúster usa las imágenes `maven:3.9.9-eclipse-temurin-21`, `eclipse-temurin:21-jre` y los servicios definidos en `proyecto/`.
- Los servicios HTTP del clúster no incluyen autenticación y escuchan en `localhost`; se ejecutan en una red local de laboratorio y no deben exponerse a redes públicas.

## 4. Instalación

### 4.1 Linux Mint

1. Instala Git, Docker, Compose y dependencias de PowerShell:

```bash
sudo apt update
sudo apt install -y git curl docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

Cierra la sesión de escritorio y vuelve a entrar para aplicar el grupo `docker`.

2. Instala PowerShell 7 en `/opt/microsoft/powershell/7`:

```bash
curl -sSL "https://github.com/PowerShell/PowerShell/releases/download/v7.7.1/powershell-7.7.1-linux-x64.tar.gz" -o /tmp/powershell.tar.gz
sudo mkdir -p /opt/microsoft/powershell/7
sudo tar zxf /tmp/powershell.tar.gz -C /opt/microsoft/powershell/7
sudo chmod +x /opt/microsoft/powershell/7/pwsh
sudo ln -sf /opt/microsoft/powershell/7/pwsh /usr/local/bin/pwsh
pwsh --version
```

3. Verifica Docker:

```bash
docker info --format '{{.ServerVersion}}'
docker compose version
```

4. Clona el repositorio y entra a la carpeta del proyecto:

```bash
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 2/APE11/proyecto"
```

5. Abre PowerShell 7:

```bash
pwsh
```

Los comandos de las secciones 5 y 6 se ejecutan dentro de `pwsh`. Para volver a Bash escribe `exit`.

### 4.2 Windows PowerShell

1. Abre PowerShell y ejecuta:

```powershell
winget install --id Git.Git -e --source winget
winget install --id Docker.DockerDesktop -e --source winget
winget install --id Microsoft.PowerShell -e --source winget
```

2. Abre **Docker Desktop** y espera hasta que su estado sea **Engine running**. Cierra y abre una terminal de PowerShell 7.

3. Verifica las herramientas:

```powershell
docker info --format '{{.ServerVersion}}'
docker compose version
pwsh --version
```

4. Clona el repositorio y entra a la carpeta del proyecto:

```powershell
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 2\APE11\proyecto"
```

5. Habilita la ejecución de scripts solo en la ventana actual si la política de Windows lo requiere:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## 5. Ejecución

Todos los comandos se ejecutan desde `Unidad 2/APE11/proyecto`, ya sea en `pwsh` sobre Linux Mint o en PowerShell 7 sobre Windows.

### 5.1 Demostración con N = 4

1. Levanta el clúster y ejecuta una ronda sin nodos bizantinos. El parámetro `-StartCluster` detiene un clúster `ape11-bft` anterior, construye la imagen, inicia los nodos y espera a que los 4 nodos coincidan en el coordinador Bully:

```powershell
./scripts/bft/run-bft.ps1 -N 4 -HonestPattern AllSI -RoundId DEMO-1 -StartCluster
```

2. Sin `-StartCluster`, reutiliza el clúster para probar rechazo y empate:

```powershell
./scripts/bft/run-bft.ps1 -N 4 -HonestPattern AllNO -RoundId DEMO-2
./scripts/bft/run-bft.ps1 -N 4 -HonestPattern Split -RoundId DEMO-3
```

3. Ejecuta una ronda con un nodo bizantino:

```powershell
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1 -HonestPattern AllSI -RoundId DEMO-4
```

El nodo `1` envía votos distintos según el destinatario. La línea `EMITTER node=1` muestra los votos por destinatario y el resultado reforzado excluye al emisor contradictorio.

4. Ejecuta rondas con dos nodos bizantinos, fuera del límite N ≥ 3f + 1 para N=4:

```powershell
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1,2 -HonestPattern Split -RoundId DEMO-5
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1,2 -HonestPattern AllSI -RoundId DEMO-6
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1,2 -HonestPattern AllNO -RoundId DEMO-7
```

5. Consulta la tabla comparativa de las rondas ejecutadas:

```powershell
./scripts/bft/bft-summary.ps1 -N 4 -ByzantineIds 1,2 -RoundIds DEMO-5,DEMO-6,DEMO-7 -Scenario DEMO-f2
```

`-ByzantineIds` en el resumen se usa para identificar qué nodos son honestos al calcular el acuerdo; el algoritmo no recibe esa lista.

### 5.2 Demostración con N = 7

Reinicia el clúster con 7 nodos; el coordinador pasa a ser el nodo `7`:

```powershell
./scripts/bft/run-bft.ps1 -N 7 -ByzantineIds 1,2 -HonestPattern AllSI -RoundId DEMO7-1 -StartCluster
./scripts/bft/run-bft.ps1 -N 7 -ByzantineIds 1,2 -HonestPattern AllNO -RoundId DEMO7-2
./scripts/bft/bft-summary.ps1 -N 7 -ByzantineIds 1,2 -RoundIds DEMO7-1,DEMO7-2 -Scenario DEMO7-f2
```

Con `N=7` y `f=2` se cumple `7 ≥ 3·2+1`. Los emisores contradictorios se excluyen y los honestos alcanzan el umbral reforzado.

### 5.3 Matriz completa de evaluación

Ejecuta los seis escenarios con tres rondas cada uno, imprime la comparación de cada escenario y apaga el clúster al terminar:

```powershell
./scripts/bft/run-bft-matrix.ps1
```

Para ejecutar solo algunos escenarios o mantener el clúster encendido:

```powershell
./scripts/bft/run-bft-matrix.ps1 -Only S03
./scripts/bft/run-bft-matrix.ps1 -Only S03,S06 -KeepRunning
```

El cambio entre N=4 y N=7 reconstruye el clúster; la matriz completa tarda varios minutos.

### 5.4 Parámetros de `run-bft.ps1`

| Parámetro | Valores | Descripción |
|---|---|---|
| `-N` | `4` o `7` | Número de nodos participantes. El coordinador es el nodo `N`. |
| `-ByzantineIds` | p. ej. `1` o `1,2` | Hasta 2 IDs distintos y menores que `N`; el coordinador es honesto. |
| `-HonestPattern` | `AllSI`, `AllNO`, `Split`, `Alternating` | Votos de los nodos honestos: todos `SI`, todos `NO`, pares `SI`/impares `NO`, o alternado según la ronda. |
| `-RoundId` | Texto único | Identificador de la ronda. Usa un valor nuevo en cada ejecución; repetirlo acumula votos en la misma ronda. |
| `-StartCluster` | Switch | Reinicia y construye el clúster de `N` nodos antes de votar. |

Los nodos bizantinos envían `SI` o `NO` de forma determinista según la paridad de `destinatario + suma de caracteres del RoundId`; la misma ronda se reproduce igual.

### 5.5 Logs y API de los nodos

Cada nodo `k` (de `1` a `N`) escucha en `http://localhost:809k`:

- `8091`: nodo 1; `8092`: nodo 2; …; `8097`: nodo 7.

Ver los contenedores y el estado Bully de cada nodo:

```powershell
docker ps --filter name=ape11-bft
1..4 | ForEach-Object { Invoke-RestMethod "http://localhost:809$_/api/coordinator/status" } | Format-Table nodeId,coordinatorId,coordinatorName,electionInProgress
```

Consulta los mensajes de consenso en los logs:

```powershell
docker logs ape11-bft-coordinator-4 2>&1 | Select-String 'BFT (RECEIVE|DECISION)'
docker logs ape11-bft-coordinator-1 2>&1 | Select-String 'BFT SEND'
```

| Línea de log | Significado |
|---|---|
| `BFT SEND round=… sender=… recipient=… vote=…` | Envío real entre contenedores. |
| `BFT RECEIVE … result=ACCEPTED`, `DUPLICATE` o `CONTRADICTION` | Validación en el receptor. |
| `BFT DECISION … equivocators=[…] result=…` | Decisión calculada por el coordinador. |

### 5.6 API REST del nodo

| Método | Ruta | Uso |
|---|---|---|
| `GET` | `/api/coordinator/status` | Estado Bully del nodo. |
| `POST` | `/api/bft/emit` | El nodo envía su voto a cada destinatario (`VotePlan`). |
| `POST` | `/api/bft/receive` | Recepción de un voto (`VoteMessage`); responde `ACCEPTED`, `DUPLICATE` o `CONTRADICTION`. |
| `GET` | `/api/bft/round/{id}?participants=N` | Vista local del nodo: votos recibidos, decisión tentativa y publicada. |
| `POST` | `/api/bft/decide` | Solo en el coordinador: `{"roundId","participants","mode","timeoutMs"}`; `mode` admite `simple` o `reinforced`. |
| `POST` | `/api/bft/round/{id}/publish` | Registra en el nodo la decisión publicada por el coordinador. |

Ejemplo de consulta de la vista del nodo 2 para la ronda `DEMO-5`:

```powershell
Invoke-RestMethod 'http://localhost:8092/api/bft/round/DEMO-5?participants=4' | ConvertTo-Json -Depth 6
```

Los datos inválidos (voto distinto de `SI`/`NO`, emisor desconocido, destinatario equivocado, otra propuesta o ronda vacía) se rechazan con HTTP `400`. Pedir una decisión a un nodo que no es el coordinador estable responde HTTP `409`.

## 6. Verificación

### 6.1 Resultados esperados

En `DEMO-1` con `N=4` y patrón `AllSI`, la salida incluye:

```text
BFT round=DEMO-1 N=4 f=0 coordinator=4 Bully=stable
SIMPLE round=DEMO-1 coordinator=4 N=4 q=3 SI=4 NO=0 missing=0 equivocation= excluded= decision=APROBADA timeout=False N>=3f+1(f_real=0)=True
REINFORCED round=DEMO-1 coordinator=4 N=4 q=3 SI=4 NO=0 missing=0 equivocation= excluded= decision=APROBADA timeout=False N>=3f+1(f_real=0)=True
NODE node=1 tentative=APROBADA published=APROBADA
```

Otros resultados esperados:

- `AllNO` termina en `decision=RECHAZADA`.
- `Split` con 4 nodos honestos produce empate 2–2 y `decision=SIN_CONSENSO`.
- En `DEMO-4` con el nodo `1` bizantino, la línea del emisor muestra votos distintos, `equivocation=1`, `excluded=1` y la decisión reforzada es `APROBADA`.
- En las rondas `DEMO-5` a `DEMO-7` con dos bizantinos y N=4, `equivocation` incluye `1,2`; el modo reforzado no alcanza `Q=3` y devuelve `SIN_CONSENSO`.
- En N=7 con dos bizantinos, los honestos alcanzan el umbral reforzado y publican una decisión coincidente.
- `bft-summary.ps1` muestra por ronda las contradicciones, la decisión simple (`q`), la reforzada (`Q`), su coincidencia (`IGUAL`, `UNA_SIN_DECISION` o `INCOMPATIBLES`) y el acuerdo entre honestos.

Estados de decisión: `APROBADA`, `RECHAZADA` o `SIN_CONSENSO`.

### 6.2 Pruebas unitarias del nodo coordinador

La imagen se construye con `mvn package`, que ejecuta las pruebas. Para ejecutarlas por separado sin generar archivos en el proyecto:

```powershell
docker run --rm -v "${PWD}/services/coordinator-node:/src:ro" maven:3.9.9-eclipse-temurin-21 sh -c "cp -r /src /app && cd /app && mvn -q -B test"
```

Las pruebas cubren: votos `SI` y `NO`, empate 2–2, duplicados, votos distintos de nodos honestos (no son contradicción), aislamiento de rondas, timeout, detección y exclusión de contradicciones, vistas locales divergentes, umbrales `q`/`Q` para N=4 y N=7, y rechazo de parámetros inválidos.

### 6.3 Apagado del clúster

Detiene y elimina solo los contenedores y la red de esta práctica, sin borrar volúmenes:

```powershell
docker compose -p ape11-bft --profile seven -f distributed/coordinator-cluster.yml -f ape11-network.yml down
```

Desde Bash en Linux Mint, ejecuta el mismo comando dentro de `pwsh` o tras salir de `pwsh` usando `docker compose` con los mismos argumentos.

## 7. Estructura del proyecto

```text
APE11/
├── README.md
└── proyecto/
    ├── README.md
    ├── .env.example
    ├── docker-compose.yml
    ├── compose.full.yml
    ├── ape11-network.yml
    ├── distributed/
    │   ├── README.md
    │   ├── coordinator-cluster.yml
    │   ├── pc1.yml
    │   ├── pc2.yml
    │   ├── pc3.yml
    │   └── pc4.yml
    ├── scripts/bft/
    │   ├── run-bft.ps1
    │   ├── run-bft-matrix.ps1
    │   └── bft-summary.ps1
    ├── services/
    │   ├── coordinator-node/
    │   ├── api-gateway/
    │   ├── autenticacion-service/
    │   ├── usuario-service/
    │   ├── votacion-service/
    │   └── resultados-service/
    └── frontend/
```

| Archivo | Función |
|---|---|
| `scripts/bft/run-bft.ps1` | Detiene/inicia el clúster, ejecuta una ronda BFT y muestra emisores, vistas y decisiones. |
| `scripts/bft/run-bft-matrix.ps1` | Ejecuta los seis escenarios de la matriz y su resumen. |
| `scripts/bft/bft-summary.ps1` | Resume rondas ya ejecutadas por API REST. |
| `distributed/coordinator-cluster.yml` | Define los nodos coordinadores 1 a 4. |
| `ape11-network.yml` | Superpone la red, nombres e imagen del clúster BFT y los nodos 5 a 7. |
| `services/coordinator-node/` | Servicio Spring Boot con Bully, consenso BFT y pruebas. |
