# APE 3 — Sincronización de procesos

[← Volver al portafolio](../../README.md)

## Descripción

La práctica resuelve problemas clásicos de concurrencia con hilos en Java: exclusión mutua, semáforos contadores, productor-consumidor y orden de ejecución entre procesos. El informe reúne los ejercicios y cada proyecto de código incluye su propio README con instalación, ejecución y verificación.

- **Informe:** [`U1_APE3_Grupo2.pdf`](U1_APE3_Grupo2.pdf)

## Ejercicios y proyectos

| Ejercicio | Tema | Implementación |
|---|---|---|
| 1. Estacionamiento | Semáforo contador | [`Estacionamiento/README.md`](Estacionamiento/README.md) |
| 2. Cajero automático | Exclusión mutua | Referencia en el informe: [repositorio de Josue Asanza](https://github.com/Josue082004/Sistemas-Distribuidos) |
| 3. Fábrica de ensamblaje | Productor-consumidor | [`Producto-Consumidor/README.md`](Producto-Consumidor/README.md) |
| 4. Cruce de vehículos | Una sola dirección activa con anti-inanición | [`Puente/README.md`](Puente/README.md) |
| 5. Centro de impresión | Orden de ejecución entre procesos | Descrito y resuelto en el informe. |

## Requisitos

- JDK 17 o superior (`java` y `javac`).
- Maven 3.9 o superior.
- Git para clonar el repositorio.
- Conexión a Internet en la primera compilación para descargar dependencias de Spring Boot.
- Puertos locales libres: `8080` (Estacionamiento y Fábrica), `8081` (Estacionamiento, según `application.properties` de respaldo) y `8082` (Puente).

## Instalación

### Linux Mint

```bash
sudo apt update
sudo apt install -y git openjdk-17-jdk maven
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE3"
java -version
mvn -version
```

### Windows PowerShell

```powershell
winget install --id Git.Git -e --source winget
winget install --id EclipseAdoptium.Temurin.21.JDK -e --source winget
Invoke-WebRequest "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.zip" -OutFile "$env:USERPROFILE\apache-maven-3.9.9-bin.zip"
Expand-Archive "$env:USERPROFILE\apache-maven-3.9.9-bin.zip" -DestinationPath "$env:USERPROFILE\apache-maven" -Force
$env:Path += ";$env:USERPROFILE\apache-maven\apache-maven-3.9.9\bin"
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos\Unidad 1\APE3"
java -version
mvn -version
```

## Ejecución

Cada subproyecto se ejecuta y verifica desde su propia carpeta. Inicia solo una aplicación a la vez: Estacionamiento y Fábrica usan el puerto `8080`.

| Proyecto | Comando Linux Mint | Comando Windows PowerShell | URL de la interfaz |
|---|---|---|---|
| Estacionamiento | `cd Estacionamiento && mvn spring-boot:run` | `cd Estacionamiento; mvn spring-boot:run` | Abrir `src/frontend/index.html` |
| Puente | `cd Puente && mvn spring-boot:run` | `cd Puente; mvn spring-boot:run` | Abrir `src/frontend/index.html` |
| Fábrica | `cd Producto-Consumidor && mvn spring-boot:run` o `docker compose up --build` | `cd Producto-Consumidor; mvn spring-boot:run` o `docker compose up --build` | `http://localhost:8080` |

Consulta el README de cada subproyecto para los pasos detallados de compilación, pruebas, peticiones de ejemplo y detención.

## Verificación de la práctica

1. Ejecuta las pruebas de cada proyecto:

Linux Mint:

```bash
cd Estacionamiento && mvn test
cd ../Puente && mvn test
cd ../Producto-Consumidor && mvn test
```

Windows PowerShell:

```powershell
cd Estacionamiento; mvn test
cd ..\Puente; mvn test
cd ..\Producto-Consumidor; mvn test
```

2. Comprueba en cada ejecución que se cumplen las propiedades de concurrencia descritas en el README del subproyecto correspondiente: límite de capacidad, exclusión de direcciones opuestas y ausencia de pérdidas en la fábrica.

## Estructura

```text
APE3/
├── README.md
├── U1_APE3_Grupo2.pdf
├── Estacionamiento/
├── Puente/
└── Producto-Consumidor/
```
