# Explicación del proyecto APE 11

## 1. ¿De qué trata?

Este directorio contiene la **APE 11 de Sistemas Distribuidos**, cuyo objetivo principal es demostrar tolerancia a fallas bizantinas (BFT) en un clúster de coordinadores. Se toma como base un sistema de votación por microservicios y se añade una simulación donde varios nodos intercambian votos `SI`/`NO` sobre la propuesta ficticia **“Aprobar Transacción”**.

La demostración permite usar cuatro o siete nodos, elegir entre cero, uno o dos nodos bizantinos, ver mensajes HTTP entre contenedores, comparar las vistas de recepción y contrastar una decisión por mayoría simple con otra reforzada que excluye emisores detectados como contradictorios. La elección del coordinador usa el algoritmo **Bully** existente: en el clúster estable gana el nodo con el ID más alto.

> **Alcance académico:** el consenso BFT implementado es didáctico, no una implementación completa de PBFT. La decisión se centraliza en el coordinador, no se autentican criptográficamente las identidades y no hay detección automática de la caída del coordinador. La condición teórica que se ilustra es `N ≥ 3f + 1`.

El repositorio también conserva el sistema de votación original de la Unidad 1 (frontend, microservicios, RabbitMQ y PostgreSQL). Para la exposición de la APE 11, el código central es `proyecto/services/coordinator-node` y los comandos principales están en `proyecto/scripts/bft`.

## 2. Cómo está organizado

```text
APE11/
├── README.md                    Guía detallada de la práctica BFT
├── tasks.md                     Checklist/estado de implementación y pruebas
├── explicacion.md               Este documento
└── proyecto/                    Aplicación base y cambios de la práctica
    ├── ape11-network.yml        Configuración aislada de Docker para BFT
    ├── distributed/             Definiciones Compose para coordinadores
    ├── scripts/bft/              Ejecución y resumen de escenarios
    ├── services/coordinator-node/ Nodo Bully y consenso BFT
    ├── services/                 Microservicios del sistema de votación
    ├── frontend/                 Interfaz React
    ├── contracts/                Contrato JSON para eventos
    ├── compose.full.yml          Composición del sistema completo
    └── documentación/recursos    Guías, configuración y diagrama
```

## 3. Qué contiene cada archivo y directorio relevante

### En la raíz `APE11/`

| Archivo | Función |
|---|---|
| `README.md` | Manual de ejecución de la APE 11: requisitos, demostración N=4/N=7, scripts, API, interpretación de resultados y limitaciones. Es la guía operativa principal para BFT. |
| `tasks.md` | Registro de fases, requerimientos y estado de las tareas de implementación y validación. Sirve como checklist, no como configuración ejecutable. |
| `explicacion.md` | Este resumen para entender y presentar el proyecto. |

### En `proyecto/`, configuración y documentación

| Archivo/directorio | Función |
|---|---|
| `README.md` | Documentación del sistema de votación original: arquitectura, flujo, puertos, instalación local y distribuida, pruebas y endpoints. Incluye información histórica que puede no describir por completo el estado actual; para BFT usar además el README de la raíz APE11. |
| `docker-compose.yml` | Entrada corta que incluye `compose.full.yml` para la aplicación completa. No es el comando recomendado para el clúster aislado de la APE 11. |
| `compose.full.yml` | Integra RabbitMQ, base y servicio de resultados, gateway, frontend y red del sistema de votación. |
| `ape11-network.yml` | Override de Compose para ejecutar el clúster de la práctica de forma aislada, con nombres/red propios y soporte para nodos adicionales mediante perfil. |
| `distributed/coordinator-cluster.yml` | Define los coordinadores Docker del clúster base de cuatro nodos y sus puertos. Se combina con `ape11-network.yml` para BFT. |
| `distributed/pc1.yml` … `pc4.yml` | Composiciones para distribuir componentes del sistema original entre cuatro computadoras. No son necesarios para la demostración BFT en una sola máquina. |
| `distributed/README.md` | Instrucciones para el despliegue distribuido del sistema original. |
| `.env.example` y `.env.pc1` … `.env.pc4` | Plantillas/configuraciones de variables para el sistema base y despliegue por PC. Los archivos de entorno pueden contener valores locales; no se deben publicar secretos. |
| `.gitignore` | Evita que archivos locales, compilados y otros artefactos se incorporen al control de versiones. |
| `contracts/voto-emitido-v1.json` | Esquema del evento versionado que representa un voto emitido para la mensajería del sistema de votación. |
| `ape_guia  11 distribuidos-signed.pdf` | Guía entregada para la actividad. |
| `Diagrama_Clases.jpeg` | Diagrama de clases del sistema base. |

### Scripts BFT (`proyecto/scripts/bft/`)

| Archivo | Función |
|---|---|
| `run-bft.ps1` | Ejecuta una ronda: puede preparar el clúster, definir N, nodos bizantinos, patrón de votos e ID de ronda; imprime envíos, vistas y decisiones. |
| `run-bft-matrix.ps1` | Ejecuta una matriz de seis escenarios (N=4/7 y f=0/1/2), con varias rondas por escenario. Permite seleccionar escenarios y conservar el clúster activo. |
| `bft-summary.ps1` | Consulta las rondas ejecutadas y muestra comparación entre decisión simple/reforzada, detección de contradicciones, condición N≥3f+1 y acuerdo observado. |

### Servicio coordinador (`proyecto/services/coordinator-node/`)

| Archivo/directorio | Función |
|---|---|
| `pom.xml` | Dependencias y configuración de compilación/pruebas Java con Maven. |
| `Dockerfile` | Construye la imagen del servicio coordinador; la práctica compila/ejecuta dentro de Docker con Java 21. |
| `src/main/resources/application.yml` | Configuración Spring Boot del nodo (puerto, ID, pares y propiedades de ejecución). |
| `CoordinatorApplication.java` | Punto de entrada de Spring Boot. |
| `service/BullyElectionService.java` | Mantiene el estado de elección y coordinación usando el algoritmo Bully, y participa en anuncios entre nodos. |
| `service/BftService.java` | Núcleo de la práctica: emisión y recepción de votos por HTTP, almacenamiento de vistas por ronda, detección de equivocación, cálculo de decisiones simple/reforzada y publicación. |
| `controller/CoordinatorController.java` | Endpoints REST de estado y elección del coordinador. |
| `controller/BftController.java` | API REST para emitir, recibir, consultar rondas, decidir y publicar resultados BFT. |
| `model/` | Objetos de datos de solicitudes/mensajes/planes de voto y decisiones que intercambia la API. |
| `src/test/java/.../BftServiceTest.java` | Pruebas de comportamiento del consenso, umbrales, contradicciones y escenarios. |
| `src/test/java/.../BftServiceValidationTest.java` | Pruebas de validación de entradas y parámetros del servicio BFT. |

### Servicios de la aplicación original (`proyecto/services/`)

Los servicios son aplicaciones Java/Spring Boot independientes. En general cada uno tiene `pom.xml` (dependencias/build), `Dockerfile` (imagen), `docker-compose.yml` (servicio y dependencias), `src/main/java` (lógica) y `src/main/resources/application.yml` (configuración). Las migraciones SQL están en `src/main/resources/db/migration` y se aplican mediante Flyway.

| Servicio | Responsabilidad y contenido principal |
|---|---|
| `api-gateway/` | Entrada REST común para el frontend. Su configuración dirige peticiones a los microservicios y hace de proxy de WebSocket. `ApiGatewayApplication`, configuración CORS y clases de proxy WebSocket. |
| `autenticacion-service/` | Registro/inicio de sesión, sesiones y emisión/validación de JWT. Incluye controladores, servicios, entidades de cuenta/sesión, repositorios, configuración de seguridad y mensajería de eventos de cuenta. `V1__init_autenticacion.sql` crea el esquema inicial. |
| `usuario-service/` | Perfiles y datos de usuarios, roles, consultas y creación de usuarios. Incluye entidad `Usuario`, repositorio, servicio/controlador, DTOs, gestión de errores y consumidor/publicador RabbitMQ para eventos de cuenta. Tiene su migración de base de datos. |
| `votacion-service/` | Elecciones, candidatos y registro de votos. Incluye controladores, entidades, repositorios, lógica de negocio, seguridad/JWT y publicación del evento de voto a RabbitMQ. Las migraciones V1–V4 mantienen/evolucionan el esquema. |
| `resultados-service/` | Consume los eventos de voto, mantiene resultados persistidos, expone consultas y publica actualizaciones por WebSocket/STOMP. Contiene listener/topología RabbitMQ, dominio/repositorios/servicios/controladores, migraciones y ejemplos de contratos/pruebas. |
| `coordinator-node/` | Clúster separado usado en la práctica para elección Bully y votación BFT. No confundirlo con los microservicios de negocio de votación. |

### Frontend (`proyecto/frontend/`)

| Archivo/directorio | Función |
|---|---|
| `package.json` / `package-lock.json` | Dependencias npm y comandos disponibles del frontend. |
| `vite.config.js` | Configura Vite y el proxy de desarrollo para API/WebSocket. |
| `index.html`, `src/main.jsx`, `src/App.jsx` | Documento HTML y puntos de entrada/renderizado de React. |
| `src/routes/` | Definición de rutas de la aplicación. |
| `src/pages/` | Pantallas generales: inicio de sesión, panel, administración y página no encontrada. |
| `src/features/` | Funcionalidades agrupadas: votación, administración y consulta de resultados; contiene componentes, llamadas API, lógica de resultados y pruebas. |
| `src/api/`, `src/hooks/`, `src/context/`, `src/utils/` | Cliente HTTP, llamadas a APIs, estado/contexto de autenticación, hooks y utilidades (incluido manejo de JWT). |
| `src/components/` | Componentes reutilizables, estructura visual y protección de rutas. |
| `src/styles*.css`, `src/styles/` | Estilos globales y específicos de las pantallas. |
| `public/`, `src/assets/` | Iconos e imágenes estáticas. |
| `Dockerfile`, `nginx.conf` | Construcción del frontend y configuración de Nginx para servirlo y reenviar API/WebSocket en despliegue. |
| `eslint.config.js`, `src/test/setup.js` | Reglas de lint y configuración común para pruebas frontend. |

### Otros archivos de apoyo

| Archivo | Función |
|---|---|
| `services/*/pom.xml` | Dependencias Java/Spring, compilación y pruebas de cada microservicio. |
| `services/*/Dockerfile` y `docker-compose.yml` | Construcción y ejecución aislada de cada servicio y, según el caso, su PostgreSQL. |
| `services/resultados-service/mvnw`, `mvnw.cmd`, `.mvn/wrapper/` | Maven Wrapper para invocar Maven sin instalarlo globalmente. |
| `services/votacion-service/SDD/` | Documentos de especificación/diseño/desarrollo del servicio de votación. |
| `scripts/resultados/` | Utilidades Node.js para publicar eventos de prueba y comprobar el gateway/resultados. |

## 4. Conceptos para explicar en clase

1. **Sistema distribuido:** los nodos son procesos independientes en contenedores; no comparten memoria y se comunican mediante HTTP.
2. **Coordinación:** Bully selecciona un coordinador. En este ejemplo, el ID más alto entre los nodos activos debe terminar como coordinador.
3. **Ronda de votación:** cada mensaje incluye ronda, propuesta, emisor, destinatario y voto. El ID de ronda separa ejecuciones para que los votos no se mezclen.
4. **Nodo honesto y bizantino:** un honesto es coherente con su patrón; un bizantino puede enviar `SI` a un receptor y `NO` a otro en la misma ronda (equivocación).
5. **Detección:** se comparan las vistas de recepción. Si el mismo emisor aparece con votos distintos para la misma ronda/propuesta, se marca como contradictorio. Un emisor honesto puede votar NO mientras otro honesto vota SI sin que eso por sí solo sea equivocación.
6. **Mayoría simple:** el umbral es `q = floor(N/2) + 1`. Si SI o NO no alcanza el umbral, queda `SIN_CONSENSO`.
7. **Modo reforzado didáctico:** `F = floor((N-1)/3)` y `Q = floor((N+F)/2)+1`; se excluyen los emisores detectados como contradictorios. Para N=4, Q=3; para N=7, Q=5.
8. **Límite teórico:** `N ≥ 3f+1`. Con N=4 se tolera f=1, pero no f=2; con N=7 se tolera f=2 según esta condición.
9. **Resultado y limitación:** comparar ambos modos permite ver que una mayoría simple puede ser engañada cuando no se cumple la condición. `SIN_CONSENSO` significa que no se alcanzó un umbral, no que todos hayan acordado.

### Guion breve para exposición

> “La práctica estudia cómo llegar a una decisión distribuida cuando algunos nodos pueden fallar o comportarse de forma maliciosa. Cada contenedor representa un nodo y se comunica con los demás por HTTP. Primero el algoritmo Bully establece quién es el coordinador. Luego se abre una ronda y cada nodo envía un voto. Los nodos bizantinos pueden equivocarse y enviar respuestas diferentes a distintos receptores. Comparamos las vistas para detectar esa contradicción y calculamos tanto una mayoría simple como una reforzada. Finalmente repetimos la prueba con cuatro y siete nodos para relacionar los resultados con la condición N ≥ 3f + 1. Es una demostración educativa, no PBFT completo.”

## 5. Requisitos y comandos para levantar la demostración BFT

### Requisitos

- Windows con PowerShell 5.1 o PowerShell 7.
- Docker Desktop iniciado y Docker Compose v2.
- Puertos 8091–8097 disponibles (se usan 8091–8094 para N=4 y hasta 8097 para N=7).
- Internet en la primera construcción para descargar imágenes y dependencias.
- No es necesario instalar Java ni Maven localmente: el build se realiza dentro de Docker.

### Preparación (PowerShell)

Desde la carpeta raíz de esta actividad:

```powershell
Set-Location 'C:\Users\Are\Desktop\Sistemas-Distribuidos\Unidad 2\APE11\proyecto'
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
docker info --format '{{.ServerVersion}}'
```

El cambio de ExecutionPolicy es solo para la ventana actual de PowerShell, y permite ejecutar los scripts `.ps1`.

### Iniciar cuatro nodos y ejecutar una ronda

```powershell
.\scripts\bft\run-bft.ps1 -N 4 -HonestPattern AllSI -RoundId CLASE-01 -StartCluster
```

Se espera `APROBADA` con cuatro votos SI. El parámetro `-StartCluster` construye y arranca los contenedores, y espera a que Bully converja. Los comandos siguientes reutilizan el clúster:

```powershell
.\scripts\bft\run-bft.ps1 -N 4 -HonestPattern AllNO -RoundId CLASE-02
.\scripts\bft\run-bft.ps1 -N 4 -HonestPattern Split -RoundId CLASE-03
.\scripts\bft\run-bft.ps1 -N 4 -ByzantineIds 1 -HonestPattern AllSI -RoundId CLASE-04
.\scripts\bft\run-bft.ps1 -N 4 -ByzantineIds 1,2 -HonestPattern Split -RoundId CLASE-05
```

Usar un `RoundId` único en cada ejecución, porque repetirlo acumula votos en la misma ronda.

### Ver nodos, coordinador y resumen

```powershell
docker ps --filter name=ape11-bft
1..4 | ForEach-Object { Invoke-RestMethod "http://localhost:809$_/api/coordinator/status" } | Format-Table nodeId,coordinatorId,coordinatorName,electionInProgress
.\scripts\bft\bft-summary.ps1 -N 4 -ByzantineIds 1,2 -RoundIds CLASE-05 -Scenario CLASE
```

### Iniciar siete nodos

Al cambiar de cuatro a siete hay que reiniciar/reconstruir el clúster:

```powershell
.\scripts\bft\run-bft.ps1 -N 7 -ByzantineIds 1,2 -HonestPattern AllSI -RoundId CLASE7-01 -StartCluster
.\scripts\bft\run-bft.ps1 -N 7 -ByzantineIds 1,2 -HonestPattern AllNO -RoundId CLASE7-02
.\scripts\bft\bft-summary.ps1 -N 7 -ByzantineIds 1,2 -RoundIds CLASE7-01,CLASE7-02 -Scenario CLASE7
```

### Ejecutar la matriz completa

```powershell
.\scripts\bft\run-bft-matrix.ps1
```

Para seleccionar escenarios y dejar los contenedores activos:

```powershell
.\scripts\bft\run-bft-matrix.ps1 -Only S03,S06 -KeepRunning
```

### Apagar solo el clúster BFT

```powershell
docker compose -p ape11-bft --profile seven -f distributed/coordinator-cluster.yml -f ape11-network.yml down
```

Este comando detiene y elimina los contenedores/red de esta práctica sin borrar volúmenes. No agregar `-v` si se desea conservar datos.

## 6. Endpoints útiles durante la demostración

Los nodos están disponibles en `http://localhost:8091` a `http://localhost:8097`.

| Método | Ruta | Uso |
|---|---|---|
| `GET` | `/api/coordinator/status` | Consultar estado de elección/coordinador. |
| `POST` | `/api/bft/emit` | Ordenar a un nodo que emita su plan de votos. |
| `POST` | `/api/bft/receive` | Recibir y validar un voto. |
| `GET` | `/api/bft/round/{id}?participants=N` | Consultar la vista local de una ronda. |
| `POST` | `/api/bft/decide` | Calcular decisión en el coordinador estable. |
| `POST` | `/api/bft/round/{id}/publish` | Registrar la decisión publicada por el coordinador. |

Ejemplo para consultar la ronda `CLASE-05` en el nodo 2:

```powershell
Invoke-RestMethod 'http://localhost:8092/api/bft/round/CLASE-05?participants=4' | ConvertTo-Json -Depth 6
```

## 7. Si se quiere levantar el sistema de votación completo

Esto es distinto de la demostración BFT. Desde `proyecto/`, la guía del proyecto define el despliegue integrado así:

```powershell
Copy-Item .env.example .env
docker compose -f compose.full.yml up -d --build
docker compose -f compose.full.yml ps
```

La interfaz se abre en `http://localhost:3000`. Para detener el sistema completo:

```powershell
docker compose -f compose.full.yml down
```

El sistema completo puede requerir preparar el perfil de administrador en la base de usuarios, según el README de `proyecto/`. No confundir esta composición con el clúster BFT aislado, cuyos puertos y proyecto Compose son diferentes.

## 8. Idea final para cerrar la explicación

La práctica hace observable un problema central de sistemas distribuidos: cada proceso puede recibir información diferente. Mediante nodos Docker, comunicación HTTP, elección de coordinador, rondas identificadas y comparación de vistas se observa qué decisiones son posibles ante comportamiento bizantino y por qué el número de nodos respecto del número de fallas importa.
