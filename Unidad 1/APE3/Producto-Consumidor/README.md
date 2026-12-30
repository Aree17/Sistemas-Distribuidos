# Fábrica de ensamblaje — Productor-consumidor

[← Volver a la APE 3](../README.md)

## Descripción

Simulación del problema clásico **productor-consumidor** con Spring Boot. Varios hilos productores fabrican piezas y las colocan en un **almacén compartido de capacidad fija de 5 piezas**; varios hilos consumidores las retiran. El sistema garantiza que:

1. El almacén nunca supera 5 piezas: un productor espera si está lleno.
2. Un consumidor nunca retira de un almacén vacío: espera hasta que haya piezas.
3. Todas las piezas producidas se consumen, sin pérdidas ni condiciones de carrera.

Una interfaz web muestra en tiempo real el estado del almacén, los contadores y la bitácora de eventos.

## Cómo funciona

- La API recibe el número de productores y consumidores, las piezas por productor y el retardo por operación.
- El servicio crea los hilos, sincroniza el acceso al almacén y registra cada evento.
- La interfaz consulta `/api/fabrica/estado` y permite iniciar y detener la simulación.

### Arquitectura

| Capa | Ubicación | Responsabilidad |
|---|---|---|
| Controlador REST | `src/main/java/com/arelys/fabrica/controller/FabricaController.java` | Endpoints `/api/fabrica/*`. |
| Servicio | `src/main/java/com/arelys/fabrica/service/FabricaService.java` | Hilos productores/consumidores y sincronización. |
| Frontend | `src/main/resources/static/` | Panel web servido por la propia aplicación. |
| Pruebas | `src/test/java/` | Prueba de carga del contexto. |

## Requisitos

- JDK 17 o superior y Maven 3.9 o superior, **o** Docker con Docker Compose v2.
- Git.
- Puerto `8080` libre.
- Navegador web y `curl` o PowerShell para la API.

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git openjdk-17-jdk maven curl docker.io docker-compose-v2
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE3/Producto-Consumidor"
```

Habilita Docker y tu usuario si aún no lo hiciste:

```bash
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

Cierra la sesión y vuelve a entrar para aplicar el grupo `docker`.

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id EclipseAdoptium.Temurin.21.JDK -e --source winget
winget install --id Docker.DockerDesktop -e --source winget
Invoke-WebRequest "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.zip" -OutFile "$env:USERPROFILE\apache-maven-3.9.9-bin.zip"
Expand-Archive "$env:USERPROFILE\apache-maven-3.9.9-bin.zip" -DestinationPath "$env:USERPROFILE\apache-maven" -Force
$env:Path += ";$env:USERPROFILE\apache-maven\apache-maven-3.9.9\bin"
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 1\APE3\Producto-Consumidor"
```

Abre Docker Desktop y espera hasta que indique **Engine running**.

## Ejecución

### Opción A — Maven

Linux Mint:

```bash
mvn clean test
mvn spring-boot:run
```

Windows PowerShell:

```powershell
mvn clean test
mvn spring-boot:run
```

### Opción B — Docker Compose

Linux Mint:

```bash
docker compose up --build
```

Windows PowerShell:

```powershell
docker compose up --build
```

La aplicación queda disponible en `http://localhost:8080`. Abre esa dirección en el navegador para usar el panel web.

## Escenarios de prueba y verificación

1. Desde el panel web, inicia una simulación con 3 productores, 2 consumidores, 8 piezas por productor y retardo de 150 ms.

2. También puedes iniciar y consultar por API.

Linux Mint:

```bash
curl -X POST "http://localhost:8080/api/fabrica/iniciar?productores=3&consumidores=2&piezas=8&retardo=150"
curl http://localhost:8080/api/fabrica/estado
```

Windows PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8080/api/fabrica/iniciar?productores=3&consumidores=2&piezas=8&retardo=150"
Invoke-RestMethod "http://localhost:8080/api/fabrica/estado"
```

Resultados esperados:

- El inicio responde con `totalPiezas: 24`, `productores: 3` y `consumidores: 2`.
- Mientras `activo` es `true`, la longitud de `almacen` nunca supera `5`.
- Al finalizar, `activo` es `false`, `producidos` y `consumidos` son `24`, `almacen` queda vacío y `logs` registra las operaciones.
- Una configuración inválida, por ejemplo `productores=0`, responde con código HTTP `400` y un mensaje de validación.

Para detener una simulación en curso:

Linux Mint:

```bash
curl -X POST http://localhost:8080/api/fabrica/detener
```

Windows PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri "http://localhost:8080/api/fabrica/detener"
```

## Detención

- Con Maven: pulsa `Ctrl+C` en la terminal donde se ejecuta `mvn spring-boot:run`.
- Con Docker Compose: pulsa `Ctrl+C` si se ejecutó en primer plano o ejecuta `docker compose down`.

## Estructura

```text
Producto-Consumidor/
├── Dockerfile
├── docker-compose.yml
├── pom.xml
├── README.md
└── src/
    ├── main/
    │   ├── java/com/arelys/fabrica/
    │   └── resources/static/
    │       ├── index.html
    │       ├── app.js
    │       └── style.css
    └── test/java/
```
