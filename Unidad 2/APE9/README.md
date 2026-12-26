[← Volver al portafolio](../../README.md)

# APE 9 — Exclusión mutua distribuida

## En qué se basa la práctica

La práctica consiste en ejecutar, analizar y modificar tres algoritmos clásicos de exclusión mutua distribuida. Compara cuántos mensajes usa cada uno, sus puntos únicos de falla y el riesgo de inanición.

- **Informe:** [`APE9_SistemasDistribuidos.pdf`](APE9_SistemasDistribuidos.pdf) ([versión editable en Word](APE9_SistemasDistribuidos.docx))
- **Código:** [`algoritmos_exclusion.py`](algoritmos_exclusion.py)

## Descripción

Programa en Python que simula **nodos distribuidos como procesos independientes** que se comunican
solo por **paso de mensajes** (colas de `multiprocessing`) y compiten por una **sección crítica (SC)**.
Implementa tres algoritmos de exclusión mutua y un experimento de inanición:

| Opción | Algoritmo | Idea |
|---|---|---|
| `centralizado` | Servidor centralizado | Un coordinador recibe REQUEST, concede permiso a un nodo a la vez y espera RELEASE. |
| `ricart` | Ricart y Agrawala | Cada nodo pide permiso a todos los demás con marcas de tiempo lógicas y entra al recibir todas las respuestas. |
| `anillo` | Anillo de token | Un único token circula por el anillo; solo quien lo tiene puede entrar a la SC. |
| `experimento` | Inanición | Todos solicitan en cada turno para observar si algún nodo se queda sin acceso. |

Al terminar cada ejecución muestra los **accesos por nodo**, el **número de mensajes** del algoritmo y el
**máximo de nodos simultáneos en la SC** (debe ser 1, lo que demuestra que no hay superposición).

Supuestos: procesos sin caídas, entrega fiable de mensajes y un único token inicial. No se simulan
particiones ni pérdida del token.

## Requisitos

- Python 3.8 o superior. Solo usa la biblioteca estándar, así que no hay que instalar paquetes con `pip`.
- Git, para clonar el repositorio.

## Instalación

### Linux

En Debian o Ubuntu:

```bash
sudo apt update
sudo apt install -y git python3
python3 --version
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 2/APE9"
```

### Windows

En PowerShell:

```powershell
winget install --id Python.Python.3.13 -e
winget install --id Git.Git -e
```

Cierra PowerShell, abre una ventana nueva y ejecuta:

```powershell
python --version
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 2\APE9"
```

También puedes instalarlos desde [python.org](https://www.python.org/downloads/), marcando **Add python.exe to PATH**, y [git-scm.com](https://git-scm.com/downloads).

## Ejecución

Desde la carpeta `Unidad 2/APE9`. Los ejemplos usan `python3`, el comando de Linux; **en Windows, escribe `python`**.

### Menú interactivo

Linux:

```bash
python3 algoritmos_exclusion.py
```

Windows:

```powershell
python algoritmos_exclusion.py
```

Elegir una opción: `1` Centralizado, `2` Ricart y Agrawala, `3` Anillo de token,
`4` Experimento de inanición, `5` Ejecutar todos.

### Por línea de comandos

```bash
python3 algoritmos_exclusion.py --algoritmo centralizado
python3 algoritmos_exclusion.py --algoritmo ricart --nodos 4 --repeticiones 3
python3 algoritmos_exclusion.py --algoritmo anillo
python3 algoritmos_exclusion.py --algoritmo experimento
python3 algoritmos_exclusion.py --algoritmo todos --rapido
```

| Parámetro | Por defecto | Descripción |
|---|---|---|
| `--algoritmo` | (menú) | `centralizado`, `ricart`, `anillo`, `experimento` o `todos`. |
| `--nodos` | 3 | Número de nodos (procesos). |
| `--repeticiones` | 2 (6 en el experimento) | Accesos por nodo, o vueltas del token en el experimento. |
| `--semilla` | 9 | Semilla aleatoria, para resultados reproducibles. |
| `--limite` | 120 | Tiempo máximo por ejecución, en segundos. |
| `--rapido` | desactivado | Reduce las esperas para una verificación rápida. |

Los tiempos de espera y de permanencia en la SC se pueden ajustar en las constantes al inicio del
archivo (`NUM_NODOS`, `ACCESOS_POR_NODO`, `ESPERA_NORMAL`, `DURACION_SC`, `ESPERA_ANILLO`, `VUELTAS_EXPERIMENTO`).

Para detener una ejecución, presiona `Ctrl+C`.

## Salida esperada

Cada evento se imprime con su tiempo relativo. Los tiempos y el orden pueden variar. Fragmento de una ejecución:

```text
=== CENTRALIZADO | 3 nodos | 2 repeticiones ===
[3.267 s] [Centralizado] Nodo 2 envía REQUEST
[3.270 s] [Centralizado] Servidor recibe REQUEST de 2
[3.270 s] [Centralizado] Servidor envía GRANT a 2
[3.271 s] [Centralizado] Nodo 2 ENTRANDO a la SC
...
RESULTADO: ejecución completa; sin superposición de secciones críticas.
Nodo 0: 2 accesos
Nodo 1: 2 accesos
Nodo 2: 2 accesos
Mensajes del algoritmo: 18
Máximo de nodos simultáneamente en SC: 1
```

Resultados con los valores predeterminados:

| Algoritmo | Accesos por nodo (0, 1, 2) | Mensajes | Cálculo |
|---|---|---|---|
| Centralizado | 2, 2, 2 | 18 | 3 mensajes × 6 accesos |
| Ricart y Agrawala | 2, 2, 2 | 24 | 2(N − 1) = 4 mensajes × 6 accesos |
| Anillo de token | 2, 1, 2 | 6 | 3 nodos × 2 vueltas |
| Experimento de inanición | 6, 6, 6 | 18 | 3 nodos × 6 vueltas |

En el anillo, un nodo puede recibir el token y decidir no entrar, por eso el nodo 1 accede una sola vez. En el experimento, el nodo 0 no espera fuera de la SC y aun así todos acceden en cada vuelta, porque siempre entrega el token al siguiente.

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| Linux: `python3: command not found` | Instala Python con `sudo apt install -y python3`. |
| Windows: no se reconoce `python` o se abre Microsoft Store | Instala Python y abre una ventana nueva. También puedes probar con `py` en lugar de `python`. |
| Windows: las tildes se ven mal | Ejecuta `chcp 65001` antes del programa o usa Windows Terminal. |
| `Se excedió el tiempo de la prueba` | Con muchos nodos o repeticiones, aumenta `--limite` o agrega `--rapido`. |
