# APE 11 — Tolerancia a fallas bizantinas (BFT)

[← Volver al portafolio](../../README.md)

## En qué se basa la práctica

Simulación de consenso con nodos bizantinos sobre el clúster de coordinadores del proyecto
"Sistema de Votación en Tiempo Real" (Unidad 1). Cada nodo es un contenedor Docker
independiente (Spring Boot, Java 21) y se comunica con los demás por HTTP real. El coordinador
se elige con el algoritmo **Bully** ya existente y es quien calcula la decisión de cada ronda.

Lo que se puede mostrar en consola:

- Votación **SI/NO** de la propuesta `Aprobar Transacción` por ronda, con mayoría estricta.
- **Nodos bizantinos** (0, 1 o 2) que envían **votos contradictorios**: SI a unos nodos y NO a otros en la misma ronda.
- **Detección** de esas contradicciones comparando lo que recibió cada nodo.
- Comparación entre **mayoría simple** y un **modo reforzado** que excluye a los emisores contradictorios.
- Escenarios con **N=4** y **N=7** nodos y el cumplimiento de la condición **N ≥ 3f + 1**.

---

## 1. Requisitos

| Requisito | Windows | Linux |
|---|---|---|
| Docker con Compose v2 | Docker Desktop en ejecución | Docker Engine y el complemento Compose |
| PowerShell | Windows PowerShell 5.1 (ya incluido) o PowerShell 7 | PowerShell 7 (`pwsh`), porque los scripts son `.ps1` |
| Puertos libres | `8091`–`8094` para N=4 y `8091`–`8097` para N=7 | Los mismos |
| Internet | Solo la primera vez, para descargar las imágenes `maven:3.9.9-eclipse-temurin-21` y `eclipse-temurin:21-jre` | Igual |

No hace falta Java ni Maven en el equipo: la compilación y las pruebas se ejecutan dentro de Docker.
El primer arranque tarda unos minutos (descarga de dependencias + pruebas unitarias en el build).

---

## 2. Archivos relevantes

```
APE11/
├── README.md                         ← este archivo
└── proyecto/
    ├── ape11-network.yml             ← override Docker aislado: red, imagen, nodos 5–7 (perfil "seven")
    ├── distributed/coordinator-cluster.yml   ← clúster base de 4 coordinadores (proyecto original)
    ├── scripts/bft/
    │   ├── run-bft.ps1               ← ejecuta UNA ronda (y opcionalmente levanta el clúster)
    │   ├── bft-summary.ps1           ← tabla comparativa de rondas ya ejecutadas (solo lectura)
    │   └── run-bft-matrix.ps1        ← los 6 escenarios (N=4/7 × f=0/1/2), 3 rondas cada uno
    └── services/coordinator-node/
        └── src/main/java/ec/unl/distribuidos/coordinator/
            ├── service/BftService.java           ← envío, recepción, detección y decisión
            ├── service/BullyElectionService.java ← elección del coordinador (Bully)
            ├── controller/BftController.java     ← API REST /api/bft/*
            └── model/VotePlan.java, VoteMessage.java, BftDecisionRequest.java
```

Todo se ejecuta con el nombre de proyecto Compose **`ape11-bft`** (contenedores `ape11-bft-coordinator-N`,
red `ape11-bft-network`). No toca otros contenedores, imágenes ni volúmenes del equipo.

---

## 3. Instalación y preparación

Sigue solo el apartado de tu sistema. Desde la sección 4, los comandos son los mismos en Windows y en Linux.

### 3.1. Windows

1. Instala [Git](https://git-scm.com/downloads) y [Docker Desktop](https://www.docker.com/products/docker-desktop/). Abre Docker Desktop y espera a que indique "Engine running".
2. Abre **PowerShell**, clona el repositorio y entra a la carpeta `proyecto`:

```powershell
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 2/APE11/proyecto"
```

3. Permite la ejecución de scripts **solo en esta ventana** (no cambia la configuración del sistema):

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

### 3.2. Linux (Ubuntu)

1. Instala Git, Docker, Compose y PowerShell 7:

```bash
sudo apt update
sudo apt install -y git docker.io docker-compose-v2
sudo snap install powershell --classic
```

En otras distribuciones, sigue las guías oficiales de [Docker Engine](https://docs.docker.com/engine/install/) y [PowerShell](https://learn.microsoft.com/powershell/scripting/install/installing-powershell-on-linux).

2. Inicia Docker y permite usarlo sin `sudo`. Después, **cierra la sesión y vuelve a entrar** para que se aplique el permiso:

```bash
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
```

3. Clona el repositorio, entra a la carpeta `proyecto` y abre PowerShell:

```bash
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 2/APE11/proyecto"
pwsh
```

A partir de aquí, escribe los comandos **dentro de `pwsh`**, no en Bash. En Linux no hace falta `Set-ExecutionPolicy`. Para salir, escribe `exit`.

### 3.3. Comprobar Docker (ambos sistemas)

```powershell
docker info --format '{{.ServerVersion}}'
docker compose version
```

---

## 4. Demostración paso a paso (N = 4)

### Paso 1 — Levantar el clúster y ejecutar una ronda sin fallas

`-StartCluster` detiene cualquier clúster `ape11-bft` anterior, construye la imagen, arranca los
nodos y **espera a que los N nodos coincidan en el coordinador Bully** (el de ID más alto) antes de votar.

```powershell
./scripts/bft/run-bft.ps1 -N 4 -HonestPattern AllSI -RoundId DEMO-1 -StartCluster
```

Resultado esperado: `decision=APROBADA` con `SI=4 NO=0`.

Opcional — ver los 4 nodos y el coordinador elegido:

```powershell
docker ps --filter name=ape11-bft
1..4 | ForEach-Object { Invoke-RestMethod "http://localhost:809$_/api/coordinator/status" } | Format-Table nodeId,coordinatorId,coordinatorName,electionInProgress
```

### Paso 2 — Rechazo y empate (consenso simple)

Las siguientes rondas reutilizan el clúster ya levantado (sin `-StartCluster`):

```powershell
./scripts/bft/run-bft.ps1 -N 4 -HonestPattern AllNO -RoundId DEMO-2
./scripts/bft/run-bft.ps1 -N 4 -HonestPattern Split -RoundId DEMO-3
```

- `AllNO` → `RECHAZADA` (`NO=4`).
- `Split` → nodos impares votan NO y pares SI: empate 2–2 → `SIN_CONSENSO`.

### Paso 3 — Un nodo bizantino (f = 1)

```powershell
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1 -HonestPattern AllSI -RoundId DEMO-4
```

En la línea `EMITTER node=1` se ve que el nodo 1 envía **SI a unos destinatarios y NO a otros**.
El coordinador lo detecta: `equivocation=1`. En modo reforzado se excluye (`excluded=1`) y los 3
honestos siguen alcanzando el umbral Q=3 → `APROBADA`. N=4 ≥ 3·1+1, la condición se cumple.

### Paso 4 — Dos nodos bizantinos (f = 2, fuera del límite)

```powershell
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1,2 -HonestPattern Split -RoundId DEMO-5
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1,2 -HonestPattern AllSI -RoundId DEMO-6
./scripts/bft/run-bft.ps1 -N 4 -ByzantineIds 1,2 -HonestPattern AllNO -RoundId DEMO-7
```

Con N=4 y f=2 **no** se cumple N ≥ 3f+1 (haría falta N=7). Se detectan ambos emisores
(`equivocation=1,2`), pero solo quedan 2 honestos y el modo reforzado no alcanza Q=3 → `SIN_CONSENSO`.
Según los votos contradictorios que llegan al coordinador, la mayoría simple puede **aprobar
engañada** (ejemplo real: ronda `S03-R1` de la matriz, simple `APROBADA` vs reforzado `SIN_CONSENSO`).
El resultado depende del ID de ronda; no se fuerza.

### Paso 5 — Tabla comparativa de las rondas

Mientras el clúster sigue levantado, `bft-summary.ps1` consulta (solo GET) las rondas ya ejecutadas:

```powershell
./scripts/bft/bft-summary.ps1 -N 4 -ByzantineIds 1,2 -RoundIds DEMO-5,DEMO-6,DEMO-7 -Scenario DEMO-f2
```

Muestra por ronda: contradicciones detectadas, decisión simple (q) y reforzada (Q), si ambas coinciden
(`IGUAL`), si una no decide (`UNA_SIN_DECISION`) o si se contradicen (`INCOMPATIBLES`), y el acuerdo
entre honestos. `-ByzantineIds` solo sirve para saber qué nodos son honestos al medir el acuerdo;
el algoritmo nunca recibe esa lista.

---

## 5. Demostración con N = 7

Hay que reiniciar el clúster con 7 nodos (el coordinador pasa a ser el nodo 7):

```powershell
./scripts/bft/run-bft.ps1 -N 7 -ByzantineIds 1,2 -HonestPattern AllSI -RoundId DEMO7-1 -StartCluster
./scripts/bft/run-bft.ps1 -N 7 -ByzantineIds 1,2 -HonestPattern AllNO -RoundId DEMO7-2
./scripts/bft/bft-summary.ps1 -N 7 -ByzantineIds 1,2 -RoundIds DEMO7-1,DEMO7-2 -Scenario DEMO7-f2
```

Con N=7 y f=2 sí se cumple N ≥ 3f+1 (7 ≥ 7): se excluyen los 2 bizantinos, los 5 honestos
coincidentes alcanzan Q=5 y todos los honestos acuerdan la decisión publicada.

---

## 6. Evaluación completa (6 escenarios × 3 rondas)

Un solo comando ejecuta todo, imprime la tabla de cada escenario y **apaga** el clúster al terminar
(tarda varios minutos porque reconstruye al pasar de N=4 a N=7):

```powershell
./scripts/bft/run-bft-matrix.ps1
```

| Escenario | N | Bizantinos | N ≥ 3f+1 | q simple | Q reforzado |
|---|---:|---|---|---:|---:|
| S01 | 4 | — | Sí | 3 | 3 |
| S02 | 4 | 1 | Sí | 3 | 3 |
| S03 | 4 | 1, 2 | **No** | 3 | 3 |
| S04 | 7 | — | Sí | 4 | 5 |
| S05 | 7 | 1 | Sí | 4 | 5 |
| S06 | 7 | 1, 2 | Sí | 4 | 5 |

Variantes:

```powershell
./scripts/bft/run-bft-matrix.ps1 -Only S03            # un escenario
./scripts/bft/run-bft-matrix.ps1 -Only S03,S06 -KeepRunning   # sin apagar al final
```

---

## 7. Cómo leer la salida de `run-bft.ps1`

| Línea | Significado |
|---|---|
| `BFT round=… N=… f=… coordinator=… Bully=stable` | Parámetros de la ronda; el clúster convergió en el coordinador. |
| `EMITTER node=X … votes=1:SI,2:NO,…` | Lo que el nodo X envió a cada destinatario. Un bizantino muestra votos distintos; un honesto, todos iguales. |
| `SIMPLE …` | Mayoría estricta `q = floor(N/2)+1` sobre los votos que recibió el coordinador. |
| `REINFORCED …` | Modo reforzado: `F = floor((N-1)/3)`, `Q = floor((N+F)/2)+1`, excluyendo los emisores contradictorios (`excluded=`). |
| `equivocation=…` | Emisores con votos contradictorios detectados al comparar las vistas de todos los receptores. |
| `missing=…`, `timeout=…` | Votos que no llegaron antes del límite de espera (750 ms en el script). |
| `N>=3f+1(f_real=…)` | Si N cumple la condición con el número real de bizantinos de la ronda. |
| `VIEW receiver=Y [1:SI,2:NO,…]` | Lo que recibió el nodo Y de cada emisor. Comparar receptores muestra la contradicción. |
| `NODE node=Y tentative=… published=…` | Decisión local tentativa del nodo Y (con sus propios votos) y la decisión publicada por el coordinador. |

Decisiones posibles: `APROBADA`, `RECHAZADA` o `SIN_CONSENSO` (ninguna opción alcanza el umbral;
**no** es un acuerdo exitoso).

### Parámetros de `run-bft.ps1`

| Parámetro | Valores | Descripción |
|---|---|---|
| `-N` | `4` o `7` | Número de nodos participantes. El coordinador es el nodo N. |
| `-ByzantineIds` | p. ej. `1` o `1,2` | Hasta 2 IDs, distintos y menores que N (el coordinador siempre es honesto). |
| `-HonestPattern` | `AllSI`, `AllNO`, `Split`, `Alternating` | Votos de los honestos: todos SI, todos NO, pares SI/impares NO, o alternado según la ronda. |
| `-RoundId` | texto | ID de ronda. **Usar uno nuevo en cada ejecución**: si se repite, los votos se acumulan en la misma ronda. |
| `-StartCluster` | switch | Reinicia y construye el clúster de N nodos antes de votar. |

El patrón bizantino es determinista: cada bizantino envía SI o NO según la paridad de
`destinatario + suma de caracteres del RoundId`, así que la misma ronda se reproduce igual.

---

## 8. Ver la comunicación en los logs de Docker

```powershell
docker logs ape11-bft-coordinator-4 2>&1 | Select-String 'BFT (RECEIVE|DECISION)'
docker logs ape11-bft-coordinator-1 2>&1 | Select-String 'BFT SEND'
```

- `BFT SEND round=… sender=… recipient=… vote=…` — envío real entre contenedores.
- `BFT RECEIVE … result=ACCEPTED | DUPLICATE | CONTRADICTION` — validación en el receptor.
- `BFT DECISION … equivocators=[…] result=…` — decisión del coordinador.

---

## 9. API REST del nodo (consultas manuales)

Puertos: nodo *k* → `http://localhost:809k` (k = 1…7).

| Método | Ruta | Uso |
|---|---|---|
| GET | `/api/coordinator/status` | Estado Bully del nodo. |
| POST | `/api/bft/emit` | El nodo envía su voto a cada destinatario (`VotePlan`). |
| POST | `/api/bft/receive` | Recepción de un voto (`VoteMessage`); devuelve ACCEPTED/DUPLICATE/CONTRADICTION. |
| GET | `/api/bft/round/{id}?participants=N` | Vista local del nodo: votos recibidos, decisión tentativa y publicada. |
| POST | `/api/bft/decide` | Solo en el coordinador: `{"roundId","participants","mode":"simple|reinforced","timeoutMs"}`. |
| POST | `/api/bft/round/{id}/publish` | Registra en el nodo la decisión publicada por el coordinador. |

Ejemplo, vista del nodo 2 para la ronda `DEMO-5`:

```powershell
Invoke-RestMethod 'http://localhost:8092/api/bft/round/DEMO-5?participants=4' | ConvertTo-Json -Depth 6
```

Los datos inválidos (voto distinto de SI/NO, emisor desconocido, destinatario equivocado, otra
propuesta, ronda vacía) se rechazan con **HTTP 400**; pedir una decisión a un nodo que no es el
coordinador estable devuelve **HTTP 409**.

---

## 10. Pruebas unitarias

Se ejecutan automáticamente en cada `docker compose … --build` (el Dockerfile corre `mvn package`).
Para lanzarlas por separado sin generar archivos en el proyecto:

```powershell
docker run --rm -v "${PWD}/services/coordinator-node:/src:ro" maven:3.9.9-eclipse-temurin-21 sh -c "cp -r /src /app && cd /app && mvn -q -B test"
```

Cubren: SI, NO, empate 2–2, duplicados, votos distintos de honestos (no son contradicción),
aislamiento de rondas, timeout, detección y exclusión de contradicciones, vistas locales divergentes,
umbrales q/Q para N=4 y N=7, y rechazo de parámetros inválidos.

---

## 11. Apagar

Detiene y elimina **solo** los contenedores y la red de esta práctica (sin `-v`, no borra volúmenes):

```powershell
docker compose -p ape11-bft --profile seven -f distributed/coordinator-cluster.yml -f ape11-network.yml down
```

---

## 12. Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `no se puede cargar … porque la ejecución de scripts está deshabilitada` (Windows) | Ejecutar `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` en la misma ventana. |
| `pwsh: command not found` (Linux) | Instalar PowerShell 7 (sección 3.2). |
| `permission denied` al usar Docker (Linux) | Ejecutar `sudo usermod -aG docker $USER`, cerrar la sesión y volver a entrar. |
| Error de sintaxis al ejecutar un `.ps1` (Linux) | El comando se escribió en Bash: abrir `pwsh` primero. |
| `Bully cluster did not converge to node N` | Comprobar `docker ps --filter name=ape11-bft`; si faltan nodos, repetir con `-StartCluster`. Para N=7 usar siempre `-N 7 -StartCluster` al cambiar desde N=4. |
| `port is already allocated` | Otro programa usa 8091–8097: liberarlo o detenerlo antes de levantar el clúster. |
| Error de conexión a Docker | Windows: abrir Docker Desktop y esperar a que indique "Engine running". Linux: `sudo systemctl start docker`. |
| Resultados extraños en una ronda | Usar un `-RoundId` nuevo; repetir un ID mezcla los votos de ambas ejecuciones. |
| El primer `-StartCluster` tarda mucho | Normal: descarga imágenes y dependencias Maven y ejecuta las pruebas en el build. |

---

## 13. Alcance y limitaciones

- Es un **mecanismo didáctico**, no PBFT completo: la agregación es centralizada en el coordinador
  Bully y las identidades de los nodos no están autenticadas (no hay firmas).
- El umbral reforzado por sí solo no garantiza consenso BFT; fuera de N ≥ 3f+1 un resultado
  correcto puede ser casual.
- El coordinador se supone honesto y estable durante las rondas. La elección Bully original se
  corrigió para que N=7 converja al arrancar: la elección inicial empieza cuando el servidor HTTP del
  nodo ya acepta peticiones, un nodo rechaza anuncios de un coordinador con ID menor que el suyo (y el
  nodo más alto se vuelve a anunciar), el coordinador reenvía su anuncio a nodos que arrancan tarde y lo
  repite cada 10 s, y un nodo sin anuncio reintenta la elección. No hay detección automática de la
  caída del coordinador.
- Proyecto base: rama `jasiel-dev`, commit `03d32d69740437dc9002f40f8d469c21ba753a65` ("Parte one")
  del repositorio `Proyecto_U1_SistemasDistribuidos`.
