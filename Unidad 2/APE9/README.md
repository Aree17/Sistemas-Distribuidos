# APE 9 — Exclusión mutua distribuida

[← Volver al portafolio](../../README.md)

## Descripción

Programa en Python que simula **nodos distribuidos como procesos independientes** que se comunican por paso de mensajes mediante colas de `multiprocessing` y compiten por una **sección crítica (SC)**. Implementa tres algoritmos clásicos de exclusión mutua y un experimento de inanición.

- **Informe:** [`APE9_SistemasDistribuidos.pdf`](APE9_SistemasDistribuidos.pdf)
- **Código:** [`algoritmos_exclusion.py`](algoritmos_exclusion.py)

| Opción | Algoritmo | Idea |
|---|---|---|
| `centralizado` | Servidor centralizado | Un coordinador recibe `REQUEST`, concede permiso a un nodo a la vez y espera `RELEASE`. |
| `ricart` | Ricart y Agrawala | Cada nodo pide permiso a todos los demás con marcas de tiempo lógicas y entra al recibir todas las respuestas. |
| `anillo` | Anillo de token | Un único token circula por los nodos en orden; solo quien posee el token puede entrar a la SC. |
| `experimento` | Experimento de inanición | Un nodo dominante retiene y cede el token para observar si los demás progresan. |
| `todos` | Ejecución comparativa | Ejecuta los cuatro modos anteriores y muestra el resumen. |

## Estructura

```text
APE9/
├── README.md
├── algoritmos_exclusion.py
└── APE9_SistemasDistribuidos.pdf
```

## Requisitos

- Python 3.10 o superior. El programa usa solo la biblioteca estándar.
- Git para clonar el repositorio.
- No usa servicios externos, contenedores ni puertos.

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git python3
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 2/APE9"
python3 --version
```

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id Python.Python.3.13 -e --source winget
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 2\APE9"
python --version
```

Para mostrar correctamente las tildes en la consola de Windows ejecuta `chcp 65001` antes del programa.

## Ejecución

### Menú interactivo

Linux Mint:

```bash
python3 algoritmos_exclusion.py
```

Windows PowerShell:

```powershell
python algoritmos_exclusion.py
```

Opciones del menú: `1` Centralizado, `2` Ricart y Agrawala, `3` Anillo de token, `4` Experimento de inanición y `5` Ejecutar todos.

### Por línea de comandos

Linux Mint:

```bash
python3 algoritmos_exclusion.py --algoritmo centralizado
python3 algoritmos_exclusion.py --algoritmo ricart --nodos 4 --repeticiones 3
python3 algoritmos_exclusion.py --algoritmo anillo
python3 algoritmos_exclusion.py --algoritmo experimento
python3 algoritmos_exclusion.py --algoritmo todos --rapido
```

Windows PowerShell:

```powershell
python algoritmos_exclusion.py --algoritmo centralizado
python algoritmos_exclusion.py --algoritmo ricart --nodos 4 --repeticiones 3
python algoritmos_exclusion.py --algoritmo anillo
python algoritmos_exclusion.py --algoritmo experimento
python algoritmos_exclusion.py --algoritmo todos --rapido
```

| Parámetro | Valor por defecto | Descripción |
|---|---|---|
| `--algoritmo` | Menú interactivo | `centralizado`, `ricart`, `anillo`, `experimento` o `todos`. |
| `--nodos` | `3` | Número de nodos (procesos). |
| `--repeticiones` | `2` (`6` en el experimento) | Accesos por nodo o vueltas del token. |
| `--semilla` | `9` | Semilla aleatoria para resultados reproducibles. |
| `--limite` | `120` | Tiempo máximo por ejecución, en segundos. |
| `--rapido` | Desactivado | Reduce las esperas para una verificación rápida. |

Los tiempos de espera y permanencia en la SC están definidos al inicio de `algoritmos_exclusion.py` en las constantes `NUM_NODOS`, `ACCESOS_POR_NODO`, `ESPERA_NORMAL`, `DURACION_SC`, `ESPERA_ANILLO` y `VUELTAS_EXPERIMENTO`.

## Verificación

Ejecuta la comparación completa con `--rapido`:

Linux Mint:

```bash
python3 algoritmos_exclusion.py --algoritmo todos --rapido
```

Windows PowerShell:

```powershell
python algoritmos_exclusion.py --algoritmo todos --rapido
```

Resultados esperados con los valores predeterminados:

| Algoritmo | Accesos por nodo (0, 1, 2) | Mensajes | Cálculo | Máximo en SC |
|---|---|---|---|---|
| Centralizado | 2, 2, 2 | 18 | 3 mensajes × 6 accesos | 1 |
| Ricart y Agrawala | 2, 2, 2 | 24 | 2(N − 1) = 4 mensajes × 6 accesos | 1 |
| Anillo de token | 2, 1, 2 | 6 | 3 nodos × 2 vueltas | 1 |
| Experimento de inanición | 6, 6, 6 | 18 | 3 nodos × 6 vueltas | 1 |

Cada ejecución muestra los eventos con tiempo relativo y termina con `RESULTADO: ejecución completa; sin superposición de secciones críticas.` y `Máximo de nodos simultáneamente en SC: 1`.

Con 4 nodos y 3 repeticiones para Ricart y Agrawala, el número de mensajes es `2 × (4 − 1) × (4 × 3) = 72` y el máximo simultáneo en SC es `1`.

Para detener una ejecución en curso pulsa `Ctrl+C`.

## Estructura del código

| Componente | Función |
|---|---|
| Nodos | Procesos independientes que solicitan entrar a la sección crítica. |
| Canal de mensajes | Colas `multiprocessing.Queue` para simular el paso de mensajes. |
| Servidor centralizado | Coordinador que serializa las solicitudes. |
| Ricart y Agrawala | Intercambio de solicitudes y respuestas con marcas de tiempo lógicas. |
| Anillo de token | Circulación del token entre nodos en orden. |
| Resumen | Conteo de accesos, mensajes y máximo de nodos en SC. |
