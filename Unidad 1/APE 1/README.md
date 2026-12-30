# APE 1 — Análisis de arquitecturas distribuidas

[← Volver al portafolio](../../README.md)

## Descripción

Práctica de análisis documental sobre arquitecturas distribuidas. El informe compara modelos **cliente-servidor**, **peer-to-peer**, **multicapa** y **microservicios**, con sus componentes, forma de comunicación y criterios de selección.

- **Informe:** [`U1_Practica1.pdf`](U1_Practica1.pdf)

## Contenido

| Tema | Enfoque |
|---|---|
| Cliente-servidor | Separación de responsabilidades entre quien solicita y quien atiende. |
| Peer-to-peer | Nodos con funciones equivalentes que comparten recursos y servicios. |
| Multicapa | Organización por capas con responsabilidades definidas. |
| Microservicios | Servicios pequeños desplegables de forma independiente. |

## Requisitos

- Un lector de PDF (visor del sistema, navegador o editor con soporte PDF).
- No requiere compilación, servidores ni bases de datos.

## Linux Mint

1. Instala Git si vas a clonar el repositorio:

```bash
sudo apt update
sudo apt install -y git
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE 1"
```

2. Abre el informe con el visor predeterminado:

```bash
xdg-open U1_Practica1.pdf
```

3. Verifica que el archivo esté presente y legible:

```bash
ls -lh U1_Practica1.pdf
pdfinfo U1_Practica1.pdf
```

`pdfinfo` pertenece al paquete opcional `poppler-utils` (`sudo apt install -y poppler-utils`).

## Windows PowerShell

1. Instala Git si vas a clonar el repositorio:

```powershell
winget install --id Git.Git -e --source winget
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 1\APE 1"
```

2. Abre el informe con el visor de PDF predeterminado:

```powershell
Start-Process .\U1_Practica1.pdf
```

3. Verifica el archivo:

```powershell
Get-Item .\U1_Practica1.pdf | Select-Object Name, Length
```

## Verificación

El informe debe abrirse correctamente y mostrar las secciones de las cuatro arquitecturas comparadas. La carpeta contiene el informe `U1_Practica1.pdf` y este `README.md`.

## Estructura

```text
APE 1/
├── README.md
└── U1_Practica1.pdf
```
