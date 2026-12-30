# APE 08 — Sincronización de relojes distribuidos

Implementa los algoritmos de Cristian y Berkeley para sincronización de relojes físicos, y los relojes lógicos de Lamport y vectores de tiempo. Los nodos se identifican como `pc1`–`pc5`; la comunicación usa TCP, salvo que Cristian también admite UDP.

## Componentes y puertos

| Algoritmo | Rol principal | Puerto predeterminado |
|---|---|---:|
| Cristian | Servidor y clientes | 5001/TCP y 5001/UDP |
| Berkeley | Coordinador `pc1` y workers | 5002/TCP |
| Lamport | Cinco nodos | 5003/TCP; control de inicio 6003/TCP |
| Vectores | Cinco nodos | 5004/TCP; control de inicio 6004/TCP |

`config/nodes.json` contiene el orden de nodos, direcciones y puertos. Edítalo para que coincida con la LAN privada del laboratorio. Los identificadores `run-id` deben ser únicos para conservar cada ejecución y sus logs.

## Requisitos

- Python 3.10 o posterior; los algoritmos usan la biblioteca estándar de Python.
- Para las ejecuciones distribuidas: cinco máquinas Linux con conectividad entre sí, Python 3, SSH por llave y fingerprints verificados. El usuario remoto configurado por los scripts es `lab`.
- Para despliegue y coordinación desde Linux: Bash, OpenSSH client y `scp`.
- Para capturar tráfico: `tcpdump` o Wireshark en una máquina con acceso al bridge o a las interfaces de la LAN de laboratorio.
- El modo predeterminado calcula ajustes sin cambiar el reloj. `--apply` se reserva para las VM del laboratorio identificadas como `pc1`–`pc5`; nunca se ejecuta en el anfitrión.

## Linux Mint / Ubuntu

Ejecuta los comandos desde el directorio `Unidad 2/APE8`.

### 1. Instalar y comprobar Python

En una terminal Bash:

```bash
python3 --version
sudo apt update
sudo apt install -y python3
```

### 2. Validar la instalación

Desde la misma carpeta, ejecuta:

```bash
python3 -m compileall -q ape08 scripts tests
python3 -m unittest discover -s tests -v
for script in scripts/*.sh; do bash -n "$script"; done
python3 -m ape08.cristian --help
python3 -m ape08.berkeley --help
python3 -m ape08.lamport --help
python3 -m ape08.vector --help
```

Las pruebas automáticas usan loopback y reloj simulado para los casos que requieren ajustes. No cambian la hora del sistema.

### 3. Ejecutar el laboratorio distribuido

Prepara cinco VM Linux en una LAN privada y configura sus direcciones en `config/nodes.json`. Configura en cada VM el hostname correspondiente (`pc1`–`pc5`), Python y el acceso SSH por llave; verifica sus fingerprints antes de conectar. La guía de preparación del laboratorio está en [`Guia_APE08_Linux_Mint.md`](Guia_APE08_Linux_Mint.md).

Desde Bash, con las llaves y fingerprints preparados:

```bash
export APE08_SSH_KEY="$HOME/.ssh/ape08_ed25519"
bash scripts/deploy.sh
```

Cada proceso de algoritmo se ejecuta en la terminal SSH de la VM indicada. Usa `Ctrl+C` para detener los servidores persistentes.

### 4. Cristian

En `pc1`, desde `~/ape08`:

```bash
python3 -m ape08.cristian server --node pc1 --transport both --run-id c01
```

En otra terminal, desde `pc2` (o desde el anfitrión con la configuración y el proyecto disponibles):

```bash
cd ~/ape08
python3 -m ape08.cristian client --node pc2 --server pc1 --transport udp --samples 1 --verify --run-id c01
```

Para una serie de medición sin aplicar cambios al reloj, mantén el servidor activo y usa, por ejemplo:

```bash
python3 -m ape08.cristian client --node pc2 --server pc1 --transport tcp --samples 20 --interval 0.25 --condition normal --run-id cbench-tcp
```

La salida informa RTT, retardo estimado, offset y hora objetivo. `--apply` solicita un cambio real de hora y solo debe utilizarse en una VM preparada; para ese modo se exige una sola muestra y se puede añadir `--verify`.

### 5. Berkeley

En `pc2`–`pc5`, inicia un worker en cada terminal SSH:

```bash
cd ~/ape08
python3 -m ape08.berkeley worker --node pc2 --run-id b01
```

Repite sustituyendo `pc2` por cada nodo. Después, en `pc1`:

```bash
cd ~/ape08
python3 -m ape08.berkeley coordinator --node pc1 --run-id b01 --verify
```

Sin `--apply`, los deltas se simulan en memoria. La salida muestra las cinco lecturas normalizadas, el promedio, los deltas y la dispersión antes y después.

### 6. Lamport y vectores

Con la llave SSH y las cinco VM disponibles, desde la raíz de APE 08 ejecuta en Bash:

```bash
bash scripts/run_lamport.sh l01 30
bash scripts/run_vector.sh v01 30
```

Los scripts esperan a que los cinco listeners estén listos, coordinan el inicio y guardan logs por nodo bajo `logs/`. Lamport verifica los 15 pares de envío y recepción. Vectores verifica los eventos independientes de `pc1` y `pc2` recibidos por `pc3`.

### 7. Capturas, análisis y cierre

Inicia la captura en una interfaz de laboratorio accesible desde el anfitrión antes de ejecutar el escenario. Por ejemplo, para Cristian:

```bash
sudo tcpdump -i virbr-ape8 -n -s 0 -U -w captures/cristian-c01.pcap 'tcp port 5001 or udp port 5001'
```

Detén `tcpdump` con `Ctrl+C` al terminar. Ajusta la interfaz y el filtro a la topología y algoritmo usados. Para recopilar logs remotos, desde Bash:

```bash
bash scripts/collect_logs.sh cristian c01
```

El analizador acepta CSV de tramas solicitud/respuesta y logs de aplicación. Consulta sus opciones con:

```bash
python3 scripts/analyze_rtt.py --help
```

Para medir latencia artificial con `tc netem`, aplica y retira la regla únicamente dentro de una VM de laboratorio y registra la condición usada. No apliques ajustes de red ni de hora en el anfitrión.

Al finalizar, detén los servidores con `Ctrl+C`, termina las capturas y apaga las VM desde el anfitrión mediante el procedimiento de la guía de laboratorio.

## Windows

Para el laboratorio de cinco nodos, utiliza una VM Linux con KVM/libvirt en un anfitrión Linux. Windows nativo permite ejecutar las pruebas locales de Python; los scripts de despliegue y coordinación están escritos para Bash.

### Pruebas locales en PowerShell

Abre PowerShell en la raíz del repositorio y ejecuta:

```powershell
Set-Location -LiteralPath "Unidad 2/APE8"
py --version
py -m compileall -q ape08 scripts tests
py -m unittest discover -s tests -v
py -m ape08.cristian --help
py -m ape08.berkeley --help
py -m ape08.lamport --help
py -m ape08.vector --help
```

Instala Python 3.10 o posterior desde python.org si `py --version` no está disponible. Para el laboratorio distribuido, abre una VM Linux que cumpla los requisitos anteriores y sigue allí los pasos Linux; ejecuta los comandos Bash dentro de esa VM.

## Archivos principales

- `ape08/`: algoritmos, protocolo y utilidades compartidas.
- `config/nodes.json`: nodos, direcciones y puertos.
- `scripts/`: despliegue, coordinación, recopilación y análisis RTT.
- `tests/`: pruebas unitarias y de integración local.
- `logs/`, `captures/`, `results/`: salidas generadas por las ejecuciones.
- `docs/`: metodología y lista de evidencias de la práctica.
