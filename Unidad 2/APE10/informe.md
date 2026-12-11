# Informe — Práctica 10: Algoritmo de elección de coordinador (Bully)

**Asignatura:** Sistemas Distribuidos  
**Práctica:** 10 — Algoritmo Bully  
**Tema:** Elección dinámica de coordinador, simulación de fallas y análisis de mensajes  
**Fecha:** 4 de diciembre de 2026  
**Estudiante:** ______________________________

---

## 1. Objetivo

Implementar y analizar el algoritmo **Bully** para elegir un nuevo coordinador
cuando el coordinador actual falla. La práctica busca:

- Representar procesos distribuidos con identificador, estado y coordinador
  conocido.
- Simular la falla del coordinador `P5`.
- Hacer que `P2` detecte la falla e inicie la elección.
- Registrar los mensajes `ELECTION`, `OK` y `COORDINATOR`.
- Verificar que el nuevo coordinador sea el proceso activo con el ID más alto.
- Medir la cantidad de mensajes y el tiempo de convergencia.
- Comparar el costo de comunicación al aumentar la cantidad de procesos.

---

## 2. Entorno y herramientas

| Elemento | Valor |
|---|---|
| Lenguaje | Java |
| JDK utilizado | Temurin 17.0.21.1+2 (OpenJDK 17) |
| Compilador | `javac 17.0.21.1` |
| Sistema de verificación | Linux |
| Editor recomendado | Visual Studio Code o cualquier editor de texto |
| Dependencias externas | Ninguna |

Comprobación del entorno:

```text
$ java -version
openjdk version "17.0.21.1" 2026-11-17
OpenJDK Runtime Environment Temurin-17.0.21.1+2 (build 17.0.21.1+2)
OpenJDK 64-Bit Server VM Temurin-17.0.21.1+2 (build 17.0.21.1+2, mixed mode, sharing)

$ javac -version
javac 17.0.21.1
```

> Nota de transparencia: en el equipo donde se verificó esta práctica no había
> un JDK instalado globalmente en el `PATH`. Se utilizó una distribución
> portátil de Temurin 17 para compilar y ejecutar. En otro equipo basta con
> instalar un JDK 17 o superior y comprobar que `java` y `javac` respondan.

### Compilación y ejecución

```bash
cd "Unidad 2/Practica_10"
./run.sh
```

El script `run.sh` compila todos los `.java` en `out/` y ejecuta la clase
principal. También se puede hacer manualmente:

```bash
mkdir -p out
javac -encoding UTF-8 -d out *.java
java -cp out PracticaBully
```

La salida completa de la ejecución se guardó en
[`resultados.txt`](resultados.txt).

---

## 3. Representación de los procesos

La clase `Proceso` representa un nodo de la simulación. Cada proceso tiene:

| Campo | Tipo | Función |
|---|---|---|
| `id` | `int` | Identificador único; determina la prioridad en Bully. |
| `activo` | `boolean` | Indica si el proceso puede enviar y recibir mensajes. |
| `coordinadorConocido` | `int` | ID del coordinador que el proceso conoce actualmente. |
| `enEleccion` | `boolean` | Evita iniciar dos elecciones simultáneas en el mismo proceso. |
| `recibioOk` | `boolean` | Indica si recibió al menos un `OK` de un proceso superior. |
| `ronda` | `int` | Número de elección; permite ignorar timeouts antiguos. |

Métodos principales:

- `enviarMensaje(...)`: crea el mensaje, lo registra y devuelve el objeto para
  que la simulación programe su entrega.
- `recibirMensaje(...)`: registra la recepción; si el proceso está inactivo,
  registra un descarte y no responde.
- `iniciarRonda()`: marca el proceso como participante de una nueva elección.
- `actualizarCoordinador(...)`: actualiza el coordinador conocido cuando llega
  un `COORDINATOR`.
- `mostrarEstado()`: imprime ID, estado y coordinador conocido.

En el escenario inicial se crean cinco procesos, `P1` a `P5`, todos activos y
con `P5` como coordinador conocido.

Fragmento representativo de `Proceso.java`:

```java
public Mensaje enviarMensaje(TipoMensaje tipo, Proceso destino, String detalle,
                             RegistroMensajes registro, long tiempo) {
    Mensaje mensaje = new Mensaje(registro.siguienteSecuenciaMensaje(), tipo,
            this.id, destino.getId(), tiempo, detalle);
    registro.registrarEnvio(mensaje, destino.isActivo());
    return mensaje;
}

public void recibirMensaje(Mensaje mensaje, RegistroMensajes registro,
                           long tiempoRecepcion) {
    if (!activo) {
        registro.registrarDescarte(mensaje, tiempoRecepcion);
        return;
    }

    registro.registrarRecepcion(mensaje, tiempoRecepcion);

    if (mensaje.getTipo() == TipoMensaje.OK) {
        this.recibioOk = true;
    } else if (mensaje.getTipo() == TipoMensaje.COORDINATOR) {
        this.coordinadorConocido = mensaje.getEmisor();
        this.enEleccion = false;
    }
}
```

---

## 4. Implementación del algoritmo Bully

### 4.1 Clases del proyecto

| Archivo | Responsabilidad |
|---|---|
| `TipoMensaje.java` | Define `ELECTION`, `OK` y `COORDINATOR`. |
| `Mensaje.java` | Almacena secuencia, tipo, emisor, receptor, tiempo y detalle. |
| `RegistroMensajes.java` | Guarda el registro cronológico y cuenta los mensajes por tipo. |
| `Proceso.java` | Estado y comunicación de cada proceso. |
| `SimulacionBully.java` | Cola de eventos, temporización y lógica del algoritmo. |
| `ResultadoSimulacion.java` | Resumen de una ejecución (coordinador, conteos y tiempos). |
| `PracticaBully.java` | Escenario de 5 procesos y pruebas con distintos tamaños. |

### 4.2 Lógica implementada

1. **Detección de la falla.** El coordinador inicial se desactiva. El proceso
   `P2` no obtiene respuesta y registra la detección de la falla.
2. **Inicio de la elección.** `P2` envía `ELECTION` a **todos** los procesos con
   ID superior, estén activos o no.
3. **Respuesta de los procesos superiores.** Un proceso activo que recibe un
   `ELECTION` de un proceso con menor ID responde `OK` y, si no está ya en una
   elección, inicia su propia elección hacia los IDs superiores.
4. **Procesos inactivos.** No se les entrega el mensaje y no responden. En el
   registro aparecen como “destino inactivo: no habrá respuesta”.
5. **Timeout.** Si un proceso no recibe ningún `OK` de un proceso superior
   activo, se autoproclama coordinador.
6. **Anuncio.** El nuevo coordinador envía `COORDINATOR` a todos los procesos
   con ID inferior y los procesos activos actualizan su coordinador conocido.
7. **Conteo y tiempo.** Cada transmisión se cuenta una sola vez. El tiempo de
   convergencia se mide desde el inicio de la elección hasta que el último
   proceso activo recibe `COORDINATOR`.

### 4.3 Modelo de tiempo

La simulación es dirigida por eventos y determinista. Para poder comparar
ejecuciones se usa un reloj lógico con estos parámetros:

| Parámetro | Valor | Significado |
|---|---:|---|
| Latencia de red | 10 ms | Tiempo de un mensaje desde el emisor hasta el receptor. |
| Procesamiento local | 2 ms | Tiempo que tarda un proceso en reaccionar y emitir la siguiente respuesta. |
| Timeout de elección | 32 ms | `3 × 10 + 2`; tiempo máximo de espera de un `OK`. |

No se modelan pérdida de mensajes, fallas durante la elección ni retardos
variables. La falla del coordinador ocurre antes de iniciar la elección. Estas
suposiciones permiten que los resultados sean reproducibles.

---

## 5. Simulación de la falla paso a paso

Escenario: `P1`…`P5` activos, `P5` coordinador inicial. Se desactiva `P5` y
`P2` inicia la elección en `t = 0 ms`.

| Tiempo | Evento |
|---:|---|
| 0 ms | `P5` se desactiva. `P2` detecta la falla e inicia la elección. |
| 0 ms | `P2` envía `ELECTION` a `P3`, `P4` y `P5`. `P5` está inactivo. |
| 10 ms | `P3` y `P4` reciben el `ELECTION` de `P2` y responden `OK`. |
| 12 ms | `P3` y `P4` inician sus propias elecciones. `P3` envía `ELECTION` a `P4` y `P5`; `P4` envía `ELECTION` a `P5`. |
| 20 ms | `P2` recibe los `OK` de `P3` y `P4`; no se autoproclama. |
| 22 ms | `P4` recibe el `ELECTION` de `P3` y responde `OK`. |
| 32 ms | `P3` recibe el `OK` de `P4`; no se autoproclama. |
| 44 ms | A `P4` se le vence el timeout: no recibió ningún `OK` de un proceso superior activo porque `P5` está inactivo. `P4` se autoproclama coordinador y envía `COORDINATOR` a `P1`, `P2` y `P3`. |
| 54 ms | `P1`, `P2` y `P3` reciben `COORDINATOR`; todos los procesos activos conocen a `P4` como nuevo coordinador. |

### ¿Por qué gana `P4`?

- `P5` es el ID más alto, pero está **inactivo**, así que no participa.
- `P3` recibió un `OK` de `P4`, que tiene un ID mayor, por lo que no se
  autoproclama: espera el anuncio del coordinador superior.
- `P2` recibió `OK` de `P3` y `P4`, así que tampoco se autoproclama.
- `P4` solo tiene procesos superiores inactivos (`P5`), no recibe ningún `OK` y
  se autoproclama. Es el proceso activo con el ID más alto.

Esta es exactamente la condición que garantiza el algoritmo Bully: gana el
proceso activo de mayor identificador.

---

## 6. Registro de mensajes intercambiados

En el escenario de 5 procesos se generaron **12 transmisiones**:

| # | Tiempo | Tipo | Emisor | Receptor | Observación |
|---:|---:|---|---|---|---|
| 1 | 0 ms | `ELECTION` | P2 | P3 | `P2` inicia la elección. |
| 2 | 0 ms | `ELECTION` | P2 | P4 | `P2` consulta a un ID superior. |
| 3 | 0 ms | `ELECTION` | P2 | P5 | `P5` está inactivo; se cuenta el envío, no hay respuesta. |
| 4 | 10 ms | `OK` | P3 | P2 | `P3` está activo y responde. |
| 5 | 10 ms | `OK` | P4 | P2 | `P4` está activo y responde. |
| 6 | 12 ms | `ELECTION` | P3 | P4 | `P3` inicia su propia elección. |
| 7 | 12 ms | `ELECTION` | P3 | P5 | `P5` inactivo. |
| 8 | 12 ms | `ELECTION` | P4 | P5 | `P4` inicia su propia elección. |
| 9 | 22 ms | `OK` | P4 | P3 | `P4` responde a `P3`. |
| 10 | 44 ms | `COORDINATOR` | P4 | P1 | `P4` anuncia que es el nuevo coordinador. |
| 11 | 44 ms | `COORDINATOR` | P4 | P2 | Actualización del coordinador conocido. |
| 12 | 44 ms | `COORDINATOR` | P4 | P3 | Actualización del coordinador conocido. |

El registro completo, con cada envío y cada recepción por separado, está en
[`resultados.txt`](resultados.txt). Un extracto es el siguiente:

```text
N.º   Tiempo    Evento      Tipo         Emisor    Receptor  Detalle
1         0 ms SISTEMA     -            -         -         Configuración: 5 procesos; coordinador inicial P5; proceso que detecta la falla P2.
2         0 ms SISTEMA     -            -         -         FALLA: se desactiva el coordinador P5.
3         0 ms SISTEMA     -            -         -         P2 no obtiene respuesta de P5 y detecta la falla del coordinador.
4         0 ms SISTEMA     -            -         -         P2 inicia elección (ronda 1).
5         0 ms ENVÍO       ELECTION     P2        P3        P2 consulta a P3
6         0 ms ENVÍO       ELECTION     P2        P4        P2 consulta a P4
7         0 ms ENVÍO       ELECTION     P2        P5        P2 consulta a P5 [destino inactivo: no habrá respuesta]
...
22       44 ms SISTEMA     -            -         -         P4 no recibe OK de ningún proceso superior activo y se autoproclama coordinador.
23       44 ms ENVÍO       COORDINATOR  P4        P1        P4 anuncia COORDINATOR a P1
...
28       54 ms RECEPCIÓN   COORDINATOR  P4        P3        recibido y procesado
```

---

## 7. Análisis de resultados

### 7.1 Resultados del escenario de 5 procesos

| Métrica | Resultado |
|---|---:|
| Procesos totales | 5 |
| Procesos activos después de la falla | 4 |
| Coordinador inicial | P5 (falló) |
| Nuevo coordinador | **P4** |
| Mensajes `ELECTION` | 6 |
| Mensajes `OK` | 3 |
| Mensajes `COORDINATOR` | 3 |
| **Mensajes totales** | **12** |
| Tiempo hasta el anuncio `COORDINATOR` | 44 ms (simulado) |
| Tiempo de convergencia | **54 ms** (simulado) |
| Elección correcta | Sí |

### 7.2 ¿Cómo se mide el tiempo de convergencia?

Se definen dos instantes:

- **Inicio de la elección:** cuando `P2` ejecuta `iniciarEleccion()` en
  `t = 0 ms`.
- **Convergencia:** cuando el último proceso activo recibe el mensaje
  `COORDINATOR` y actualiza su coordinador conocido.

El tiempo de convergencia es la diferencia entre ambos instantes. Se reporta
también el tiempo hasta el **anuncio** (cuando el nuevo coordinador envía
`COORDINATOR`), que en este caso es 44 ms; la diferencia de 10 ms corresponde a
la latencia del último mensaje.

El tiempo real de CPU que tarda la simulación se mide con `System.nanoTime()` y
se incluye como dato referencial, pero no representa el tiempo de red del
algoritmo.

### 7.3 Pruebas con diferentes cantidades de procesos

En todas las pruebas, el coordinador inicial es `P(N)` y falla; la elección la
inicia `P2`.

| N | Activos | Coordinador final | `ELECTION` | `OK` | `COORDINATOR` | Total | Anuncio | Convergencia | Tiempo real* |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 3 | 2 | P2 | 1 | 0 | 1 | 2 | 32 ms | 42 ms | 0.038 ms |
| 5 | 4 | P4 | 6 | 3 | 3 | 12 | 44 ms | 54 ms | 0.121 ms |
| 7 | 6 | P6 | 15 | 10 | 5 | 30 | 44 ms | 54 ms | 0.251 ms |
| 10 | 9 | P9 | 36 | 28 | 8 | 72 | 44 ms | 54 ms | 0.538 ms |
| 20 | 19 | P19 | 171 | 153 | 18 | 342 | 44 ms | 54 ms | 1.748 ms |
| 50 | 49 | P49 | 1176 | 1128 | 48 | 2352 | 44 ms | 54 ms | 5.485 ms |

\* Tiempo real de CPU de una ejecución; varía entre equipos y ejecuciones. No
forma parte del modelo del algoritmo.

### 7.4 Costo de comunicación

Para `N` procesos, con `P(N)` como coordinador que falla, quedan `N-1`
procesos activos. Cada proceso `Pj` (desde `P2` hasta `P(N-1)`) inicia una
elección y envía `ELECTION` a todos los IDs superiores:

```text
ELECTION(N) = (N-2)(N-1) / 2
```

Este conteo incluye los `ELECTION` enviados al coordinador caído `P(N)`: el
algoritmo consulta a todos los IDs superiores, aunque el destino esté inactivo.
Esos mensajes se transmiten, pero no reciben respuesta.

Los `OK` provienen de los procesos activos superiores. Para `Pj` hay
`N-1-j` procesos activos superiores, así que:

```text
OK(N) = (N-3)(N-2) / 2
```

El nuevo coordinador `P(N-1)` envía `COORDINATOR` a los `N-2` procesos
inferiores:

```text
COORDINATOR(N) = N-2
```

Sumando:

```text
M(N) = (N-2)(N-1)/2 + (N-3)(N-2)/2 + (N-2)
     = (N-2)(N-1)
     = N² - 3N + 2
```

Por tanto, el costo de comunicación es **O(N²)**. Al pasar de 5 a 50 procesos,
los mensajes crecen de 12 a 2352: aproximadamente 196 veces más.

### 7.5 Comparación del tiempo

El tiempo simulado de convergencia es **54 ms para N ≥ 4**. Esto ocurre porque
todos los procesos superiores reciben el `ELECTION` inicial de `P2` casi al
mismo tiempo y comienzan sus elecciones en paralelo. El proceso activo de mayor
ID espera su timeout de 32 ms y luego difunde `COORDINATOR`; la latencia de
entrega agrega 10 ms. El resultado es independiente de `N` mientras el proceso
de mayor ID activo sea `P(N-1)`.

Para `N = 3`, `P2` es el mayor proceso activo porque `P3` falló. `P2` espera
directamente el timeout y se autoproclama; por eso su convergencia es 42 ms.

En una red real con ancho de banda limitado, la serialización de más mensajes
haría crecer el tiempo con `N`. La simulación usa latencia constante y no
modela contención, de modo que aísla el comportamiento lógico del algoritmo:
**el costo se paga principalmente en cantidad de mensajes, no en rondas**. Por
ejemplo, si el canal transmitiera un mensaje por milisegundo, solo la
transmisión de los 2352 mensajes de `N = 50` ocuparía al menos 2.35 s, frente a
los 12 ms de `N = 5`.

---

## 8. Validación de los resultados esperados

| Resultado esperado | Comprobación |
|---|---|
| La elección selecciona un nuevo coordinador después de la falla. | `P4` queda como coordinador. |
| El coordinador elegido es el proceso activo con mayor ID. | IDs activos: P1, P2, P3, P4; el mayor es P4. |
| Se registran `ELECTION`, `OK` y `COORDINATOR`. | El registro contiene los tres tipos. |
| Se puede determinar la cantidad de mensajes. | 6 + 3 + 3 = 12. |
| Se puede analizar el tiempo de convergencia. | 54 ms simulados; 44 ms hasta el anuncio. |
| Se comprende el costo de comunicación. | `M(N) = (N-2)(N-1)`, crecimiento O(N²). |

Además, el programa valida automáticamente que el conteo coincida con
`M(N) = (N-2)(N-1)` en todas las pruebas y que el coordinador final sea el
mayor ID activo.

---

## 9. Evidencias

Las evidencias se generaron a partir de la ejecución real del programa. La
transcripción completa está en [`resultados.txt`](resultados.txt) y las capturas
en la carpeta [`evidencias/`](evidencias/).

| Evidencia solicitada | Archivo / sección | Qué demuestra |
|---|---|---|
| Verificación de `java -version` y `javac -version` | `evidencias/01_entorno.png` | El JDK y el compilador están disponibles y son compatibles. |
| Carpeta del proyecto y archivos | `evidencias/02_estructura.png` | Están las clases fuente, el script de ejecución y la documentación. |
| Código de la clase `Proceso` | `evidencias/03_codigo_proceso.png` | Se implementan ID, estado, coordinador y envío/recepción. |
| Creación de los cinco procesos y estados | `evidencias/04_estado_inicial.png` | `P1`…`P5` existen y `P5` es el coordinador inicial. |
| Ejecución inicial con `P5` como coordinador | `evidencias/04_estado_inicial.png` | Estado inicial antes de la falla. |
| Desactivación de `P5` y detección por `P2` | `evidencias/05_falla_deteccion.png` | `P5` se desactiva y `P2` detecta la falla. |
| Registro de `ELECTION`, `OK` y `COORDINATOR` | `evidencias/06_registro_mensajes.png` | Se registran envíos, recepciones, tipos, emisor, receptor y tiempo. |
| Proceso elegido como coordinador | `evidencias/07_resultados.png` | `P4` es el nuevo coordinador y es el mayor ID activo. |
| Tabla de pruebas con diferentes cantidades | `evidencias/08_pruebas.png` | Se comparan mensajes y tiempos para N = 3, 5, 7, 10, 20 y 50. |

### 9.1 Versiones de Java

```text
$ java -version
openjdk version "17.0.21.1" 2026-11-17
OpenJDK Runtime Environment Temurin-17.0.21.1+2 (build 17.0.21.1+2)
OpenJDK 64-Bit Server VM Temurin-17.0.21.1+2 (build 17.0.21.1+2, mixed mode, sharing)

$ javac -version
javac 17.0.21.1
```

### 9.2 Estado inicial

```text
1. ESTADO INICIAL (P5 es el coordinador)
  P1  | ACTIVO   | coordinador conocido: P5
  P2  | ACTIVO   | coordinador conocido: P5
  P3  | ACTIVO   | coordinador conocido: P5
  P4  | ACTIVO   | coordinador conocido: P5
  P5  | ACTIVO   | coordinador conocido: P5
```

### 9.3 Falla y detección

```text
2. FALLA Y DETECCIÓN
  P5 fue desactivado. P2 no recibe respuesta y detecta la falla.

3         0 ms SISTEMA     -            -         -         P2 no obtiene respuesta de P5 y detecta la falla del coordinador.
4         0 ms SISTEMA     -            -         -         P2 inicia elección (ronda 1).
```

### 9.4 Estado final y resultado

```text
3. ESTADO FINAL (después de la elección)
  P1  | ACTIVO   | coordinador conocido: P4
  P2  | ACTIVO   | coordinador conocido: P4
  P3  | ACTIVO   | coordinador conocido: P4
  P4  | ACTIVO   | coordinador conocido: P4
  P5  | INACTIVO | coordinador conocido: P5

4. RESULTADOS DE LA ELECCIÓN
  Nuevo coordinador: P4
  Mensajes ELECTION: 6
  Mensajes OK: 3
  Mensajes COORDINATOR: 3
  Mensajes totales: 12
  Tiempo hasta el anuncio COORDINATOR: 44 ms (simulado)
  Tiempo de convergencia (último proceso notificado): 54 ms (simulado)
  Elección correcta: SÍ
```

> Las capturas de la carpeta `evidencias/` se renderizaron con estilo de terminal
> a partir de la salida real del programa. Si el docente solicita capturas
> tomadas directamente de la pantalla, se puede ejecutar `./run.sh` y capturar
> la terminal; el contenido es el mismo que el de `resultados.txt`.

### 9.5 Capturas generadas

![Verificación de java -version y javac -version](evidencias/01_entorno.png)

*Figura 1. Verificación del JDK y del compilador.*

![Estructura de la carpeta del proyecto](evidencias/02_estructura.png)

*Figura 2. Archivos fuente, script de ejecución y documentación.*

![Código de la clase Proceso](evidencias/03_codigo_proceso.png)

*Figura 3. Implementación de la clase `Proceso`.*

![Estado inicial de los cinco procesos](evidencias/04_estado_inicial.png)

*Figura 4. Creación de `P1`…`P5` y estado inicial con `P5` como coordinador.*

![Desactivación de P5 y detección por P2](evidencias/05_falla_deteccion.png)

*Figura 5. Falla de `P5` y detección por parte de `P2`.*

![Registro de mensajes ELECTION, OK y COORDINATOR](evidencias/06_registro_mensajes.png)

*Figura 6. Registro cronológico completo de mensajes y eventos.*

![Estado final y proceso elegido como coordinador](evidencias/07_resultados.png)

*Figura 7. Resultado de la elección: `P4` es el nuevo coordinador.*

![Pruebas con diferentes cantidades de procesos](evidencias/08_pruebas.png)

*Figura 8. Comparación de mensajes y tiempos para distintos valores de `N`.*

![Análisis y conclusiones](evidencias/09_analisis.png)

*Figura 9. Análisis final del costo de comunicación y del tiempo.*

---

## 10. Preguntas de control

### 10.1 ¿Cuál es el propósito del algoritmo Bully?

Elegir de forma determinista un nuevo coordinador entre los procesos que siguen
activos cuando el coordinador actual falla o deja de responder. El algoritmo
garantiza que el elegido sea el proceso activo con el identificador más alto.

### 10.2 ¿Qué condición debe cumplir un proceso para convertirse en coordinador?

Debe estar **activo** y tener el **ID más alto** entre los procesos activos. En
la práctica, esto significa que no recibe ningún mensaje `OK` de un proceso
superior activo; al vencer su timeout, se autoproclama y difunde
`COORDINATOR`.

### 10.3 ¿Qué mensajes intervienen en la elección?

- `ELECTION`: lo envía un proceso que inicia una elección a los procesos con ID
  superior.
- `OK`: lo envía un proceso superior activo para indicar que puede asumir la
  elección.
- `COORDINATOR`: lo difunde el nuevo coordinador para informar su elección a los
  procesos inferiores.

### 10.4 ¿Qué ocurre si el proceso con mayor ID está activo?

Responde `OK` a las elecciones de los procesos inferiores, inicia su propia
elección, no recibe `OK` de ningún proceso superior activo y se autoproclama
coordinador. Los procesos inferiores dejan de competir y esperan su
`COORDINATOR`. En el escenario de la práctica, si `P5` estuviera activo, sería
el coordinador en lugar de `P4`.

### 10.5 ¿Cuál es la principal ventaja del algoritmo Bully?

Es simple, determinista y fácil de implementar. Garantiza que el coordinador sea
el proceso activo de mayor ID, lo que evita ambigüedades y permite una
recuperación rápida ante la falla del coordinador. Además, no requiere un
coordinador central que decida quién debe ganar.

### 10.6 ¿Qué desventaja presenta en sistemas con muchos nodos?

Genera una cantidad de mensajes cuadrática, `O(N²)`, porque cada proceso que
inicia una elección consulta a todos los procesos superiores. Con muchos nodos
esto produce congestión, mayor carga de red y más tiempo de procesamiento. El
algoritmo también depende de timeouts: un timeout mal ajustado puede provocar
autoproclamaciones prematuras o esperas innecesarias.

### 10.7 ¿Cómo afecta una falla simultánea de varios procesos?

Si fallan varios procesos, la elección continúa entre los sobrevivientes y gana
el activo de mayor ID. Sin embargo, aumentan los timeouts, los reintentos y la
probabilidad de que la elección tarde más. Si las fallas ocurren **durante** la
elección, varios procesos podrían autoproclamarse coordinadores y producirse
una partición o “split-brain”; para evitarlo se necesitan detectores de fallas
más robustos, membership estable y mecanismos de consenso adicionales. Si
fallan todos los procesos, no es posible elegir coordinador.

### 10.8 ¿Qué diferencia existe entre detección de fallas y elección de coordinador?

La **detección de fallas** determina si un proceso está vivo o no, normalmente
mediante heartbeats, pings y timeouts. La **elección de coordinador** es el
procedimiento que, una vez detectada la falla, decide cuál de los procesos
activos debe asumir el rol de coordinador. La detección es la entrada o disparador;
la elección es el protocolo de decisión que produce el nuevo líder.

---

## 11. Declaración de uso de inteligencia artificial

Para el desarrollo de esta práctica se utilizó un asistente de inteligencia
artificial como apoyo para:

- Estructurar las clases Java y el motor de simulación por eventos.
- Revisar la lógica del algoritmo Bully y la definición del tiempo de
  convergencia.
- Redactar y organizar este informe.
- Generar las tablas de resultados y las evidencias a partir de la ejecución.

El código fue compilado y ejecutado, y los resultados presentados corresponden
a esa ejecución. El estudiante debe revisar, comprender y poder explicar el
funcionamiento del algoritmo y del código antes de la entrega.

---

## 12. Bibliografía

- Garcia-Molina, H. (1982). *Elections in a Distributed Computing System*.
  IEEE Transactions on Computers, C-31(1), 48–59.
- Tanenbaum, A. S., & van Steen, M. (2017). *Distributed Systems: Principles
  and Paradigms* (3rd ed.). Maarten van Steen.
- Coulouris, G., Dollimore, J., Kindberg, T., & Blair, G. (2012). *Distributed
  Systems: Concepts and Design* (5th ed.). Addison-Wesley.
- Oracle. (2021). *Java SE 17 API Specification*.
  https://docs.oracle.com/en/java/javase/17/docs/api/

---

## 13. Conclusiones

- El algoritmo Bully eligió correctamente a `P4` como nuevo coordinador tras la
  falla de `P5`, porque `P4` era el proceso activo con el ID más alto.
- Se registraron y contaron los tres tipos de mensajes. Para 5 procesos se
  generaron 12 mensajes: 6 `ELECTION`, 3 `OK` y 3 `COORDINATOR`.
- El tiempo de convergencia simulado fue de 54 ms (44 ms hasta el anuncio más
  10 ms de latencia). El tiempo real de CPU es pequeño y solo se reporta como
  referencia.
- El costo de comunicación crece de forma cuadrática: `M(N) = (N-2)(N-1)`. Las
  pruebas con 3, 5, 7, 10, 20 y 50 procesos confirmaron la fórmula y mostraron
  que el coordinador elegido siempre fue el mayor ID activo.
- La principal ventaja de Bully es su simplicidad y determinismo; su principal
  limitación es el volumen de mensajes en sistemas grandes y la dependencia de
  los timeouts.
- La simulación permitió separar el costo lógico (mensajes y rondas) del costo
  físico (tiempo de CPU y latencia de red), y comprender por qué el algoritmo es
  adecuado para sistemas pequeños o moderados.
