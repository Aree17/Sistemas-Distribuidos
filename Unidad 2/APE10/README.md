# Práctica 10 — Algoritmo de elección de coordinador (Bully)

Implementación en Java de una simulación del algoritmo **Bully** para elegir
un nuevo coordinador cuando el coordinador actual falla.

## Escenario solicitado

- Cinco procesos: `P1`, `P2`, `P3`, `P4` y `P5`.
- `P5` es el coordinador inicial.
- `P5` falla y `P2` detecta la falla.
- `P2` inicia la elección.
- El algoritmo elige como nuevo coordinador al proceso activo con el ID más
  alto. En este escenario, `P4`.
- El nuevo coordinador difunde el mensaje `COORDINATOR`.
- Se registran todos los mensajes `ELECTION`, `OK` y `COORDINATOR`, el número
  total de mensajes y el tiempo de convergencia.

## Requisitos

- **JDK 17 o superior** (`java` y `javac` disponibles en el `PATH`).
- No se utilizan dependencias externas ni bibliotecas de terceros.

Comprobar la instalación:

```bash
java -version
javac -version
```

## Cómo compilar y ejecutar

Desde la carpeta `Unidad 2/APE10`:

```bash
./run.sh
```

El script compila todos los archivos `.java` en `out/` y ejecuta
`PracticaBully`.

También se puede hacer manualmente:

```bash
mkdir -p out
javac -encoding UTF-8 -d out *.java
java -cp out PracticaBully
```

## Archivos

| Archivo | Descripción |
|---|---|
| `TipoMensaje.java` | Enum con los tipos `ELECTION`, `OK` y `COORDINATOR`. |
| `Mensaje.java` | Representa una transmisión entre dos procesos. |
| `RegistroMensajes.java` | Registro cronológico y conteo de mensajes. |
| `Proceso.java` | Proceso con ID, estado, coordinador conocido y envío/recepción de mensajes. |
| `SimulacionBully.java` | Motor de simulación dirigido por eventos y algoritmo Bully. |
| `ResultadoSimulacion.java` | Resumen de una ejecución. |
| `PracticaBully.java` | Programa principal, escenario de 5 procesos y pruebas con distintos tamaños. |
| `resultados.txt` | Transcripción completa de la ejecución. |
| `informe.md` | Informe de la práctica, análisis y respuestas a las preguntas de control. |
| `run.sh` | Compilación y ejecución en Linux/macOS. |

## Modelo de tiempo

La simulación usa un reloj lógico y determinista:

- Latencia de red por mensaje: **10 ms**.
- Procesamiento local: **2 ms**.
- Timeout de elección: **32 ms** (`3 × 10 + 2`).

El **tiempo de convergencia** se mide desde el inicio de la elección hasta que
el último proceso activo recibe `COORDINATOR`. En el escenario de 5 procesos es
de **54 ms** simulados. El tiempo real de CPU que tarda la simulación también se
muestra, pero es solo referencial.

## Resultado esperado

```text
Nuevo coordinador: P4
Mensajes ELECTION: 6
Mensajes OK: 3
Mensajes COORDINATOR: 3
Mensajes totales: 12
Tiempo hasta el anuncio COORDINATOR: 44 ms (simulado)
Tiempo de convergencia: 54 ms (simulado)
```

Para `N` procesos, con `P(N)` como coordinador que falla y `P2` como iniciador,
el total de mensajes es:

```text
M(N) = (N - 2) × (N - 1)
```

Por tanto, el costo de comunicación crece de forma cuadrática, `O(N²)`, mientras
que el tiempo simulado de convergencia se mantiene en 54 ms para `N >= 4`
porque las elecciones de los procesos superiores se ejecutan en paralelo.

## Resultados de las pruebas

| N | Activos | Coordinador | ELECTION | OK | COORDINATOR | Total | Convergencia |
|---:|---:|---|---:|---:|---:|---:|---:|
| 3 | 2 | P2 | 1 | 0 | 1 | 2 | 42 ms |
| 5 | 4 | P4 | 6 | 3 | 3 | 12 | 54 ms |
| 7 | 6 | P6 | 15 | 10 | 5 | 30 | 54 ms |
| 10 | 9 | P9 | 36 | 28 | 8 | 72 | 54 ms |
| 20 | 19 | P19 | 171 | 153 | 18 | 342 | 54 ms |
| 50 | 49 | P49 | 1176 | 1128 | 48 | 2352 | 54 ms |

Todos los conteos coinciden con `M(N) = (N-2)(N-1)` y el coordinador elegido
es siempre el proceso activo con el ID más alto.

## Documentación

El informe completo, con el paso a paso de la falla, el registro de mensajes,
el análisis, las evidencias y las respuestas a las preguntas de control, está en
[`informe.md`](informe.md). La salida completa del programa está en
[`resultados.txt`](resultados.txt).
