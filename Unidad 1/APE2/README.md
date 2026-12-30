# APE 2 — Comunicación cliente-servidor con archivos

[← Volver al portafolio](../../README.md)

## Descripción

Un cliente y un servidor independientes se comunican mediante dos archivos de texto en la carpeta compartida `canal/`. El cliente escribe un mensaje, el servidor lo lee, lo convierte a mayúsculas y escribe la respuesta; el cliente muestra el resultado.

- **Guía original:** [`ape_guia  2 distribuidos-signed-signed-firmado.pdf`](<ape_guia  2 distribuidos-signed-signed-firmado.pdf>)
- **Informe:** [`U1_APE2_Informe.pdf`](U1_APE2_Informe.pdf)

## Cómo funciona

Cada línea de los archivos tiene el formato `identificador|texto`. El identificador asocia cada respuesta con su solicitud y permite que el servidor ignore mensajes ya procesados.

```text
cliente/cliente.py ──escribe──► canal/entrada_servidor.txt
                                      │
servidor/servidor.py ──lee────────────┘
servidor/servidor.py ──escribe─► canal/salida_servidor.txt
                                      │
cliente/cliente.py ◄──lee─────────────┘
```

## Estructura

```text
APE2/
├── README.md
├── servidor/
│   └── servidor.py
├── cliente/
│   └── cliente.py
├── canal/
│   ├── .gitignore
│   ├── entrada_servidor.txt   (se crea al ejecutar)
│   └── salida_servidor.txt    (se crea al ejecutar)
└── evidencias/                (capturas de ejecución)
```

## Requisitos

- Python 3.10 o superior. Los scripts usan solo la biblioteca estándar.
- Git para clonar el repositorio.
- Linux Mint o Windows con PowerShell.

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git python3
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE2"
```

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id Python.Python.3.13 -e --source winget
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 1\APE2"
python --version
```

Cierra y abre PowerShell después de instalar Python si el comando `python` no estaba disponible antes.

## Ejecución

Abre dos terminales en la carpeta `Unidad 1/APE2`.

### Linux Mint

Terminal 1 — inicia el servidor y déjalo en ejecución:

```bash
python3 servidor/servidor.py
```

Terminal 2 — inicia el cliente:

```bash
python3 cliente/cliente.py
```

Cuando el cliente pida el mensaje, escribe `hola mundo` y pulsa `Enter`. Para cerrar el cliente escribe `salir`.

### Windows PowerShell

Terminal 1 — inicia el servidor:

```powershell
python servidor\servidor.py
```

Terminal 2 — inicia el cliente:

```powershell
python cliente\cliente.py
```

Escribe `hola mundo` y pulsa `Enter`; escribe `salir` para cerrar el cliente.

## Verificación

1. El cliente debe mostrar la respuesta en mayúsculas:

```text
Respuesta: HOLA MUNDO
```

2. Comprueba que los archivos del canal contienen el mensaje y la respuesta.

Linux Mint:

```bash
cat canal/entrada_servidor.txt
cat canal/salida_servidor.txt
```

Windows PowerShell:

```powershell
Get-Content canal\entrada_servidor.txt
Get-Content canal\salida_servidor.txt
```

3. El servidor debe seguir activo hasta que lo detengas con `Ctrl+C` en la Terminal 1.

## Detención y limpieza

1. En la Terminal 1 pulsa `Ctrl+C` para detener el servidor.
2. Elimina los archivos generados si quieres repetir la práctica desde cero.

Linux Mint:

```bash
rm -f canal/entrada_servidor.txt canal/salida_servidor.txt
```

Windows PowerShell:

```powershell
Remove-Item canal\entrada_servidor.txt, canal\salida_servidor.txt -ErrorAction SilentlyContinue
```

## Evidencias

En `evidencias/` se guardan las capturas de la ejecución del cliente y del servidor. La carpeta `canal/` conserva su `.gitignore` para que los archivos temporales no se versionen.
