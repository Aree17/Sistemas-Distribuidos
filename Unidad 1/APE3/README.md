# APE 3 — Sincronización de procesos

[← Volver al portafolio](../../README.md)

## En qué se basa la práctica

La práctica resuelve problemas clásicos de concurrencia con hilos en Java: exclusión mutua, semáforos contadores, productor-consumidor y orden de ejecución entre procesos. Fue un trabajo grupal.

- **Informe:** [`U1_APE3_Grupo2.pdf`](U1_APE3_Grupo2.pdf)

## Ejercicios

| Ejercicio | Tema | Código |
|---|---|---|
| 1. Estacionamiento | Semáforo contador | [`Estacionamiento`](Estacionamiento/README.md) |
| 2. Cajero automático | Exclusión mutua | [Repositorio de Josue Asanza](https://github.com/Josue082004/Sistemas-Distribuidos), según el informe |
| 3. Fábrica de ensamblaje | Productor-consumidor | [`Producto-Consumidor`](Producto-Consumidor/README.md) |
| 4. Cruce de vehículos | Una sola dirección activa | [`Puente`](Puente/README.md) |
| 5. Centro de impresión | Orden entre procesos | Descrito en el informe |

## Requisitos

- JDK 17 o superior y Maven 3.6.3 o superior.
- Git, para descargar el repositorio.
- Internet en la primera ejecución, para descargar las dependencias.

## Instalación

### Linux

En Debian o Ubuntu:

```bash
sudo apt update
sudo apt install -y git openjdk-17-jdk maven
java -version
mvn -version
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE3"
```

Si tu distribución no ofrece `openjdk-17-jdk`, instala `openjdk-21-jdk`.

### Windows

En PowerShell:

```powershell
winget install --id EclipseAdoptium.Temurin.21.JDK -e
winget install --id Git.Git -e
```

Maven no está en `winget`, así que se descarga de Apache y se agrega al `PATH` del usuario:

```powershell
Invoke-WebRequest https://archive.apache.org/dist/maven/maven-3/3.9.9/binaries/apache-maven-3.9.9-bin.zip -OutFile "$env:TEMP/maven.zip"
Expand-Archive "$env:TEMP/maven.zip" -DestinationPath "$HOME/maven"
[Environment]::SetEnvironmentVariable('Path', [Environment]::GetEnvironmentVariable('Path','User') + ";$HOME\maven\apache-maven-3.9.9\bin", 'User')
```

Cierra PowerShell, abre una ventana nueva y ejecuta:

```powershell
java -version
mvn -version
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE3"
```

Si `mvn -version` muestra otro Java, revisa la variable de entorno `JAVA_HOME`.

## Ejecución

| Proyecto | Puerto | Interfaz |
|---|---|---|
| Estacionamiento | 8080 | Archivo `src/frontend/index.html` |
| Producto-Consumidor | 8080 | <http://localhost:8080> |
| Puente | 8082 | Archivo `src/frontend/index.html` |

Los pasos están en el README de cada proyecto. `Estacionamiento` y `Producto-Consumidor` usan el mismo puerto, así que no se pueden ejecutar a la vez.
