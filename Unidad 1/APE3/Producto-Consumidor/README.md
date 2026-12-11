# Fábrica de Ensamblaje — Productor-Consumidor

## Descripción

Simulación del problema clásico **Productor-Consumidor** con Spring Boot. Varios hilos productores
fabrican piezas y las colocan en un **almacén compartido de capacidad fija (5 piezas)**; varios
hilos consumidores las retiran. El sistema garantiza que:

1. El almacén nunca supera 5 piezas (un productor espera si está lleno).
2. Un consumidor nunca retira de un almacén vacío (espera hasta que haya piezas).
3. Todas las piezas producidas se consumen, sin pérdidas ni condiciones de carrera.

Una interfaz web muestra en tiempo real el estado del almacén, los contadores y la bitácora de eventos.

## Arquitectura

| Capa | Ubicación | Contenido |
|---|---|---|
| Controlador REST | `src/main/java/com/arelys/fabrica/controller/FabricaController.java` | Endpoints `/api/fabrica/*` |
| Servicio | `src/main/java/com/arelys/fabrica/service/FabricaService.java` | Hilos productores/consumidores y sincronización |
| Frontend | `src/main/resources/static/` (`index.html`, `app.js`, `style.css`) | Panel de control; consulta el estado periódicamente |
| Contenedor | `Dockerfile`, `docker-compose.yml` | Build con Maven (Java 17) e imagen JRE |

**Sincronización** (`FabricaService`):

- `ArrayBlockingQueue` de capacidad 5 como almacén.
- Semáforo `espacios` (inicia en 5): huecos libres; el productor lo adquiere antes de colocar.
- Semáforo `elementos` (inicia en 0): piezas disponibles; el consumidor lo adquiere antes de retirar.
- Un `mutex` protege el acceso al recurso compartido.
- Un contador de productores activos permite detectar el fin de la producción y cerrar a los consumidores.

## Requisitos

- **Opción A (recomendada):** Docker Desktop con Docker Compose.
- **Opción B:** Java 17 o superior y Maven 3.8+.
- Puerto **8080** libre.

## Ejecución

### Opción A — Docker Compose

Desde la carpeta `Unidad 1/APE3/Producto-Consumidor`:

```powershell
docker compose up --build
```

Abrir **http://localhost:8080** en el navegador.

Para detener: `Ctrl + C` y luego

```powershell
docker compose down
```

> El servicio tiene `restart: always`: si se levanta en segundo plano (`docker compose up -d --build`),
> seguirá activo y se reiniciará con Docker hasta ejecutar `docker compose down`.

### Opción B — Maven

```powershell
mvn spring-boot:run
```

Abrir **http://localhost:8080**.

## Uso

1. En la interfaz, configurar el número de **productores** (1–10), **consumidores** (1–10),
   **piezas por productor** (1–50) y el **retardo** por operación (0–6000 ms).
2. Pulsar **Iniciar** y observar cómo el almacén se llena y vacía sin superar 5 piezas.
3. Ajustar la velocidad en caliente o pulsar **Detener**.

## API REST

| Método | Ruta | Parámetros | Descripción |
|---|---|---|---|
| POST | `/api/fabrica/iniciar` | `productores`, `consumidores`, `piezas`, `retardo` (opcionales) | Inicia la simulación |
| POST | `/api/fabrica/detener` | — | Detiene todos los hilos |
| POST | `/api/fabrica/velocidad` | `retardo` | Cambia el retardo por operación |
| GET | `/api/fabrica/estado` | — | Estado del almacén, contadores y bitácora |

Los valores fuera de rango devuelven **HTTP 400** con el motivo.

Ejemplo desde PowerShell:

```powershell
Invoke-RestMethod -Method Post "http://localhost:8080/api/fabrica/iniciar?productores=3&consumidores=2&piezas=10&retardo=500"
Invoke-RestMethod "http://localhost:8080/api/fabrica/estado"
```

## Documentación adicional

- `constitution.md`: objetivos, criterios de verificación y patrones aplicados.
- `style.md`: guía visual de la interfaz.
