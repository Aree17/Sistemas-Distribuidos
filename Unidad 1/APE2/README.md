# APE 2 — Comunicación cliente-servidor con archivos

[← Volver al portafolio](../../README.md)

## En qué se basa la práctica

Un cliente y un servidor, desarrollados como proyectos independientes, se comunican únicamente a través de dos archivos de texto. El cliente escribe un mensaje, el servidor lo convierte a mayúsculas y el cliente lee el resultado.

- **Guía original:** [`ape_guia  2 distribuidos-signed-signed-firmado.pdf`](<ape_guia  2 distribuidos-signed-signed-firmado.pdf>)
- **Informe:** [`U1_APE2_Informe.pdf`](U1_APE2_Informe.pdf)

## Estructura

```text
APE2/
├── servidor/servidor.py    → revisa la entrada y escribe la respuesta
├── cliente/cliente.py      → envía mensajes y muestra la respuesta
├── canal/                  → carpeta compartida, fuera de ambos proyectos
│   ├── entrada_servidor.txt   (se crea al ejecutar)
│   └── salida_servidor.txt    (se crea al ejecutar)
└── evidencias/             → capturas de la ejecución
```

Cada línea de los archivos tiene la forma `identificador|texto`. El identificador relaciona cada respuesta con su mensaje y evita que el servidor lo procese dos veces.

## Requisitos

- Linux con Python 3.8 o superior. No se necesitan librerías externas.
- Git, para descargar el repositorio.

## Instalación en Linux

En Debian o Ubuntu:

```bash
sudo apt update
sudo apt install -y git python3
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE2"
```

En otras distribuciones, instala `git` y `python3` con su gestor de paquetes.

## Ejecución

Abre tres terminales en la carpeta `Unidad 1/APE2`.

**Terminal 1: servidor (se inicia primero)**

```bash
python3 servidor/servidor.py
```

**Terminal 2: cliente**

```bash
python3 cliente/cliente.py
```

**Terminal 3: ver cómo se llenan los archivos**

```bash
tail -f canal/entrada_servidor.txt canal/salida_servidor.txt
```

Escribe varios mensajes en el cliente. Con `salir` termina el cliente y con `Ctrl+C` se detienen el servidor y `tail`.

## Resultado esperado

```text
Mensaje: hola mundo
Enviado con id c193e8a5. Esperando respuesta...
Respuesta: HOLA MUNDO
```

El identificador cambia en cada envío.

## Evidencias

Las capturas se tomaron en una terminal de Windows; el código es el mismo que se ejecuta en Linux.

| Captura | Qué muestra |
|---|---|
| [Servidor](evidencias/01_servidor.png) | Tres mensajes procesados |
| [Cliente](evidencias/02_cliente.png) | Los mensajes enviados y sus respuestas |
| [Entrada](evidencias/03_entrada_llenandose.png) | `entrada_servidor.txt` llenándose |
| [Salida](evidencias/04_salida_procesada.png) | `salida_servidor.txt` con los resultados |
| [Sin servidor](evidencias/05_sin_servidor.png) | Aviso del cliente cuando nadie responde |

## Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `Sin respuesta: comprueba que el servidor esté en ejecución.` | Inicia el servidor. El mensaje pendiente se procesará al arrancar. |
| `tail` indica que el archivo no existe | Inicia primero el servidor, que crea ambos archivos. |
| `Permission denied` al escribir en `canal/` | Da permiso a tu usuario: `chmod u+rwx canal`. |
| Quieres empezar desde cero | Detén ambos programas y ejecuta `rm -f canal/*.txt`. |
