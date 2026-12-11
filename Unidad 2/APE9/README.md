# APE9 — Exclusión mutua distribuida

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

- Python **3.8 o superior**. Solo usa la biblioteca estándar: no hay que instalar nada.
- Funciona en Windows, Linux y WSL.

## Ejecución

Desde la carpeta `Unidad 2/APE9`:

### Menú interactivo

```powershell
python algoritmos_exclusion.py
```

Elegir una opción: `1` Centralizado, `2` Ricart y Agrawala, `3` Anillo de token,
`4` Experimento de inanición, `5` Ejecutar todos.

### Por línea de comandos

```powershell
python algoritmos_exclusion.py --algoritmo centralizado
python algoritmos_exclusion.py --algoritmo ricart --nodos 4 --repeticiones 3
python algoritmos_exclusion.py --algoritmo anillo
python algoritmos_exclusion.py --algoritmo experimento
python algoritmos_exclusion.py --algoritmo todos --rapido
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

## Salida esperada

Cada evento se imprime con su tiempo relativo, por ejemplo:

```
=== CENTRALIZADO | 3 nodos | 2 repeticiones ===
[2.114 s] [Centralizado] Nodo 0 envía REQUEST
[2.248 s] [Centralizado] Nodo 0 ENTRANDO a la SC
[2.266 s] [Centralizado] Nodo 0 SALIENDO de la SC
...
RESULTADO: ejecución completa; sin superposición de secciones críticas.
Nodo 0: 2 accesos
Nodo 1: 2 accesos
Nodo 2: 2 accesos
Mensajes del algoritmo: 18
```

> En la consola de Windows algunas tildes pueden verse mal; para evitarlo ejecutar antes
> `chcp 65001` o usar Windows Terminal.
