# Simulador de puente de dirección única

[← Volver a la APE 3](../README.md)

## Descripción

Simulación del problema clásico de un **puente de un solo carril**: pueden cruzarlo varios vehículos en una misma dirección, pero nunca vehículos en direcciones opuestas al mismo tiempo. La solución incluye **anti-inanición** para que una dirección no monopolice el puente.

El backend en **Spring Boot** implementa la sincronización con un monitor (`synchronized`, `wait()` y `notifyAll()`); el frontend en HTML, CSS y JavaScript representa el flujo de vehículos.

## Cómo funciona

- Los vehículos de dirección Norte y Sur intentan entrar al puente.
- Si el puente está libre o ya está siendo usado por la misma dirección, el vehículo entra.
- Si hay vehículos esperando en la dirección opuesta, se alterna el turno para evitar inanición.
- La API REST permite iniciar la simulación, consultar el estado y limpiar los eventos.

### Arquitectura

| Capa | Ubicación | Responsabilidad |
|---|---|---|
| Controlador REST | `src/main/java/controller/` | Endpoints `/api/puente/*`. |
| Servicio | `src/main/java/service/` | Monitor de sincronización y hilos de vehículos. |
| Modelo y DTO | `src/main/java/model/`, `dto/` | Vehículos, direcciones, eventos y respuestas JSON. |
| Frontend | `src/frontend/` | Interfaz visual que consume la API en `http://localhost:8080`. |
| Pruebas | `src/test/java/miproyecto/puente/` | Prueba de carga del contexto. |

## Requisitos

- JDK 17 o superior y Maven 3.9 o superior.
- Git.
- Puerto `8080` libre.
- Navegador web y `curl` o PowerShell para la API.

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git openjdk-17-jdk maven curl
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE3/Puente"
```

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id EclipseAdoptium.Temurin.21.JDK -e --source winget
Invoke-WebRequest "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.zip" -OutFile "$env:USERPROFILE\apache-maven-3.9.9-bin.zip"
Expand-Archive "$env:USERPROFILE\apache-maven-3.9.9-bin.zip" -DestinationPath "$env:USERPROFILE\apache-maven" -Force
$env:Path += ";$env:USERPROFILE\apache-maven\apache-maven-3.9.9\bin"
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 1\APE3\Puente"
```

## Ejecución

### Linux Mint

1. Ejecuta las pruebas:

```bash
mvn clean test
```

Resultado esperado: `Tests run: 1, Failures: 0, Errors: 0, Skipped: 0` y `BUILD SUCCESS`.

2. Inicia la aplicación:

```bash
mvn spring-boot:run
```

3. Abre el frontend en otra terminal:

```bash
xdg-open src/frontend/index.html
```

La aplicación usa `http://localhost:8080`; `application.properties` también declara el puerto `8082` como alternativa.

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

Con la aplicación en ejecución, inicia 4 vehículos del Norte y 4 del Sur con tiempos de cruce de 200 a 400 ms.

Linux Mint:

```bash
curl -X POST http://localhost:8080/api/puente/iniciar \
  -H "Content-Type: application/json" \
  -d '{"vehiculosNorte":4,"vehiculosSur":4,"tiempoMinMs":200,"tiempoMaxMs":400}'

curl http://localhost:8080/api/puente/estado
```

Windows PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8080/api/puente/iniciar" -ContentType "application/json" -Body '{"vehiculosNorte":4,"vehiculosSur":4,"tiempoMinMs":200,"tiempoMaxMs":400}'
Invoke-RestMethod "http://localhost:8080/api/puente/estado"
```

Resultados esperados:

- La petición `POST` responde `{"mensaje":"Simulación iniciada"}`.
- `direccionActual` solo toma los valores `NORTE`, `SUR` o `NINGUNA`; no hay vehículos de ambas direcciones cruzando a la vez.
- Al finalizar, `ejecutando` es `false`, `direccionActual` es `NINGUNA`, `vehiculosNorte` y `vehiculosSur` son `0`, `totalCruzados` es `8` y `maxSimultaneos` es mayor que `0`.
- El arreglo `eventos` registra entradas y salidas en el orden en que ocurrieron.
- El frontend muestra el cruce de vehículos y los contadores sin mezclar direcciones.

Para limpiar los eventos:

Linux Mint:

```bash
curl -X DELETE http://localhost:8080/api/puente/limpiar
```

Windows PowerShell:

```powershell
Invoke-RestMethod -Method Delete -Uri "http://localhost:8080/api/puente/limpiar"
```

## Detención

Pulsa `Ctrl+C` en la terminal de `mvn spring-boot:run`.

## Estructura

```text
Puente/
├── pom.xml
├── README.md
└── src/
    ├── frontend/
    │   ├── index.html
    │   ├── app.js
    │   └── style.css
    ├── main/
    │   ├── java/
    │   │   ├── config/
    │   │   ├── controller/
    │   │   ├── dto/
    │   │   ├── model/
    │   │   ├── miproyecto/puente/PuenteApplication.java
    │   │   ├── service/
    │   │   └── util/
    │   └── resources/application.properties
    └── test/java/miproyecto/puente/
        └── PuenteApplicationTests.java
```
