# APE 10 — Algoritmo de elección de coordinador (Bully)

[← Volver al portafolio](../../README.md)

## Descripción

Simulación en Java del algoritmo **Bully**, que elige un nuevo coordinador cuando el actual falla. La práctica mide la cantidad de mensajes y el tiempo simulado hasta la convergencia.

- **Informe:** [`U2_APE10_Ajila_Arelys.pdf`](U2_APE10_Ajila_Arelys.pdf)

## Escenario solicitado

- Cinco procesos: `P1`, `P2`, `P3`, `P4` y `P5`.
- `P5` es el coordinador inicial.
- `P5` falla y `P2` detecta la falla.
- `P2` inicia la elección.
- El algoritmo elige como nuevo coordinador al proceso activo con el ID más alto: en este escenario, `P4`.
- El nuevo coordinador difunde el mensaje `COORDINATOR`.
- Se registran todos los mensajes `ELECTION`, `OK` y `COORDINATOR`, el número total de mensajes y el tiempo de convergencia.

## Estructura

```text
APE10/
├── README.md
├── run.sh
├── TipoMensaje.java
├── Mensaje.java
├── RegistroMensajes.java
├── Proceso.java
├── SimulacionBully.java
├── ResultadoSimulacion.java
├── PracticaBully.java
└── U2_APE10_Ajila_Arelys.pdf
```

| Archivo | Función |
|---|---|
| `TipoMensaje.java` | Enum con los tipos `ELECTION`, `OK` y `COORDINATOR`. |
| `Mensaje.java` | Transmisión entre dos procesos. |
| `RegistroMensajes.java` | Registro cronológico y conteo de mensajes. |
| `Proceso.java` | Proceso con ID, estado, coordinador conocido y envío/recepción de mensajes. |
| `SimulacionBully.java` | Motor de simulación dirigido por eventos y algoritmo Bully. |
| `ResultadoSimulacion.java` | Resumen de una ejecución. |
| `PracticaBully.java` | Programa principal con el escenario de 5 procesos y pruebas con distintos tamaños. |
| `run.sh` | Compilación y ejecución en Linux Mint. |
| `U2_APE10_Ajila_Arelys.pdf` | Informe de la práctica. |

## Requisitos

- JDK 17 o superior, que incluye `java` y `javac`. Un JRE no incluye el compilador.
- Git.
- No usa dependencias externas, red ni puertos.

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git openjdk-17-jdk
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 2/APE10"
java -version
javac -version
```

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id EclipseAdoptium.Temurin.21.JDK -e --source winget
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 2\APE10"
java -version
javac -version
```

Cierra y abre PowerShell después de instalar el JDK si los comandos no aparecen de inmediato.

## Ejecución

### Linux Mint

```bash
chmod +x run.sh
./run.sh
```

El script elimina la carpeta `out/`, compila todos los archivos `.java` y ejecuta `PracticaBully`. También puedes compilar y ejecutar manualmente:

```bash
mkdir -p out
javac -encoding UTF-8 -d out *.java
java -cp out PracticaBully
```

### Windows PowerShell

```powershell
New-Item -ItemType Directory -Force out
javac -encoding UTF-8 -d out *.java
java -cp out PracticaBully
```

El programa termina solo y muestra el resultado en la terminal.

## Verificación

La salida del escenario de cinco procesos debe incluir:

```text
Nuevo coordinador: P4
Mensajes ELECTION: 6
Mensajes OK: 3
Mensajes COORDINATOR: 3
Mensajes totales: 12
Tiempo hasta el anuncio COORDINATOR: 44 ms (simulado)
Tiempo de convergencia: 54 ms (simulado)
```

El programa imprime además los resultados para distintos tamaños de sistema. Para `N` procesos, con `P(N)` como coordinador que falla y `P2` como iniciador, el total de mensajes es `M(N) = (N − 2) × (N − 1)`, por lo que el costo crece de forma cuadrática `O(N²)`.

| N | Activos | Coordinador | ELECTION | OK | COORDINATOR | Total | Convergencia |
|---:|---:|---|---:|---:|---:|---:|---:|
| 3 | 2 | P2 | 1 | 0 | 1 | 2 | 42 ms |
| 5 | 4 | P4 | 6 | 3 | 3 | 12 | 54 ms |
| 7 | 6 | P6 | 15 | 10 | 5 | 30 | 54 ms |
| 10 | 9 | P9 | 36 | 28 | 8 | 72 | 54 ms |
| 20 | 19 | P19 | 171 | 153 | 18 | 342 | 54 ms |
| 50 | 49 | P49 | 1176 | 1128 | 48 | 2352 | 54 ms |

## Modelo de tiempo

La simulación usa un reloj lógico y determinista:

- Latencia de red por mensaje: `10 ms`.
- Procesamiento local: `2 ms`.
- Timeout de elección: `32 ms` (`3 × 10 + 2`).
- Tiempo de convergencia: desde el inicio de la elección hasta que el último proceso activo recibe `COORDINATOR`; en el escenario de 5 procesos es `54 ms` simulados.

## Limpieza

La carpeta `out/` contiene las clases compiladas y está ignorada por Git. Para eliminarla:

Linux Mint:

```bash
rm -rf out
```

Windows PowerShell:

```powershell
Remove-Item -Recurse -Force out -ErrorAction SilentlyContinue
```
