# Estacionamiento concurrente con semáforo contador

[← Volver a la APE 3](../README.md)

## Descripción

Simulación interactiva de un estacionamiento de capacidad limitada. El backend en **Spring Boot** controla el acceso de los vehículos con un **semáforo contador** y expone el estado por HTTP; el frontend en HTML, CSS y JavaScript muestra los eventos y las métricas en tiempo real.

## Cómo funciona

- Cada vehículo es un hilo que intenta ocupar un espacio.
- El semáforo limita la cantidad de vehículos estacionados simultáneamente al valor `capacidad`.
- Al terminar su tiempo de permanencia, el vehículo libera el espacio y el semáforo permite el paso al siguiente.
- La API REST permite iniciar la simulación, consultar el estado y limpiar los eventos.

### Arquitectura

| Capa | Ubicación | Responsabilidad |
|---|---|---|
| Controlador REST | `src/main/java/miproyecto/estacionamiento/controller/` | Endpoints `/api/estacionamiento/*`. |
| Servicio | `src/main/java/miproyecto/estacionamiento/service/` | Semáforo, hilos de vehículos y métricas. |
| Modelo y DTO | `src/main/java/miproyecto/estacionamiento/model/`, `dto/` | Vehículos, eventos y respuestas JSON. |
| Configuración web | `src/main/java/miproyecto/estacionamiento/config/` | CORS para el frontend local. |
| Frontend | `src/frontend/` | Interfaz visual que consume la API en `http://localhost:8080`. |

## Requisitos

- JDK 17 o superior y Maven 3.9 o superior.
- Git.
- Puerto `8080` libre.
- Navegador web para el frontend y `curl` o PowerShell para la API.

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git openjdk-17-jdk maven curl
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE3/Estacionamiento"
```

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id EclipseAdoptium.Temurin.21.JDK -e --source winget
Invoke-WebRequest "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.zip" -OutFile "$env:USERPROFILE\apache-maven-3.9.9-bin.zip"
Expand-Archive "$env:USERPROFILE\apache-maven-3.9.9-bin.zip" -DestinationPath "$env:USERPROFILE\apache-maven" -Force
$env:Path += ";$env:USERPROFILE\apache-maven\apache-maven-3.9.9\bin"
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 1\APE3\Estacionamiento"
```

## Ejecución

### Linux Mint

1. Compila y ejecuta las pruebas:

```bash
mvn clean test
```

Resultado esperado: `Tests run: 1, Failures: 0, Errors: 0, Skipped: 0` y `BUILD SUCCESS`.

2. Inicia la aplicación y déjala en ejecución en esa terminal:

```bash
mvn spring-boot:run
```

3. Abre el frontend en otra terminal:

```bash
xdg-open src/frontend/index.html
```

La aplicación queda disponible en `http://localhost:8080` y el frontend se conecta a esa dirección.

### Windows PowerShell

1. Ejecuta las pruebas:

```powershell
mvn clean test
```

2. Inicia la aplicación:

```powershell
mvn spring-boot:run
```

3. Abre el frontend en otra ventana:

```powershell
Start-Process .\src\frontend\index.html
```

## Escenarios de prueba y verificación

Con la aplicación en ejecución, inicia una simulación de 8 vehículos con capacidad para 3 y permanencia de 300 a 600 ms.

Linux Mint:

```bash
curl -X POST http://localhost:8080/api/estacionamiento/iniciar \
  -H "Content-Type: application/json" \
  -d '{"totalVehiculos":8,"capacidad":3,"tiempoMinMs":300,"tiempoMaxMs":600}'

curl http://localhost:8080/api/estacionamiento/estado
```

Windows PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8080/api/estacionamiento/iniciar" -ContentType "application/json" -Body '{"totalVehiculos":8,"capacidad":3,"tiempoMinMs":300,"tiempoMaxMs":600}'
Invoke-RestMethod "http://localhost:8080/api/estacionamiento/estado"
```

Resultados esperados:

- La petición `POST` responde `{"mensaje":"Simulación iniciada"}`.
- Mientras `ejecutando` es `true`, `ocupados` nunca supera `capacidad`.
- Al finalizar, `ejecutando` es `false`, `ocupados` es `0` y `maxSimultaneos` es `3`.
- El arreglo `eventos` registra las entradas y salidas de los 8 vehículos.
- En el frontend se observa la animación de los vehículos y el contador de ocupación sin superar la capacidad.

Para limpiar los eventos antes de otra prueba:

Linux Mint:

```bash
curl -X DELETE http://localhost:8080/api/estacionamiento/limpiar
```

Windows PowerShell:

```powershell
Invoke-RestMethod -Method Delete -Uri "http://localhost:8080/api/estacionamiento/limpiar"
```

## Detención

Pulsa `Ctrl+C` en la terminal donde se ejecuta `mvn spring-boot:run`.

## Estructura

```text
Estacionamiento/
├── pom.xml
├── README.md
└── src/
    ├── frontend/
    │   ├── index.html
    │   ├── app.js
    │   └── style.css
    ├── main/
    │   ├── java/miproyecto/estacionamiento/
    │   └── resources/application.properties
    └── test/java/miproyecto/estacionamiento/
        └── EstacionamientoApplicationTests.java
```
