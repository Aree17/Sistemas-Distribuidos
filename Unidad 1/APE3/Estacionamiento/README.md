[← Volver a la APE 3](../README.md)

# Simulador de Estacionamiento Concurrente

## Descripción
Este proyecto es una simulación interactiva de un estacionamiento con capacidad limitada. El objetivo principal es demostrar el uso de **semáforos contadores** en un entorno de programación concurrente para controlar el acceso a un recurso limitado (los espacios de estacionamiento).

El sistema está compuesto por un backend desarrollado en **Spring Boot (Java)** que gestiona la concurrencia, y un frontend en **HTML/CSS/JavaScript** que se conecta mediante peticiones HTTP para visualizar los eventos en tiempo real.

## Arquitectura del Sistema

El proyecto sigue una arquitectura **Cliente-Servidor** dividida en dos partes claramente separadas:

### 1. Backend (Spring Boot)
Ubicación: `src/main/java/miproyecto/estacionamiento/`
El backend está diseñado siguiendo el patrón de arquitectura en capas (MVC):

- **`controller/`**: Expone los endpoints REST (`/iniciar`, `/estado`, `/limpiar`). Recibe las peticiones del frontend y delega la lógica al servicio.
- **`service/`**: Contiene la lógica de negocio. Aquí se implementa el semáforo (`java.util.concurrent.Semaphore`) y el pool de hilos para simular los vehículos concurrentes.
- **`model/`**: Define las entidades del dominio (`Vehiculo`, `EventoLog`).
- **`dto/`**: Objetos de Transferencia de Datos (`VehiculoRequest`, `EstadoResponse`) para estructurar el JSON de entrada y salida.
- **`util/`**: Utilidades transversales como el `LogBuffer` (buffer thread-safe para guardar los logs en memoria).
- **`config/`**: Configuración global, como el `WebConfig` para permitir CORS (Cross-Origin Resource Sharing).

### 2. Frontend (Vanilla Web)
Ubicación: `src/frontend/`
- **`index.html`**: Estructura semántica de la interfaz.
- **`style.css`**: Estilos basados en un diseño "Editorial Oscuro".
- **`app.js`**: Lógica del cliente. Realiza un *polling* cada 500ms al backend para obtener el estado actualizado y anima los vehículos basándose en los eventos devueltos.


## ¿Cómo funciona la simulación?

1. Al presionar **"Iniciar simulación"**, el frontend envía una petición `POST` al backend con la cantidad de vehículos (ej. 10) y la capacidad del estacionamiento (ej. 4).
2. El backend inicializa un **Semáforo contador** con el valor de la capacidad.
3. Se crea un pool de hilos (`ExecutorService`). Por cada vehículo, se lanza un hilo (`VehiculoWorker`).
4. Cada hilo ejecuta la siguiente lógica:
    - Registra en el log que el vehículo "llegó".
    - Llama a `semaphore.acquire()`. Si hay espacio, el semáforo disminuye su contador y el vehículo entra. Si el contador está en 0, el hilo se **bloquea** hasta que alguien libere un espacio.
    - Simula un tiempo de estacionamiento aleatorio.
    - Al terminar, llama a `semaphore.release()`, liberando el espacio para el siguiente vehículo bloqueado.
5. El frontend lee el estado y el log, y pinta los autos en pantalla, manteniendo la interfaz actualizada en tiempo real.


## ¿Se logró lo solicitado?

### Objetivo General
> *Implementar mecanismos de exclusión mutua y sincronización para proteger secciones críticas, garantizando que no se produzcan condiciones de carrera al acceder a recursos compartidos.*

**Sí se logró.** El estacionamiento nunca supera su capacidad máxima, demostrando que el semáforo protege el recurso compartido.

### Criterios de la Rúbrica (Guía Práctica)
- **Resultado Esperado:** Vehículos dentro ≤ 4.
    - **Verificación:** Se ejecutó la simulación con 10 vehículos y capacidad 4. El campo `Máx. simultáneos` en el frontend y en el backend arrojó exactamente **4**. Los vehículos adicionales esperaron su turno en la cola lógica bloqueados por el hilo.
- **Resultado Esperado:** El sistema muestra un log claro de quién entra y sale, respetando el límite.
    - **Verificación:** La bitácora muestra eventos intercalados de entrada y salida (`Vehículo X INGRESA`) que son consecuentes con los eventos de salida (`Vehículo Y SALE`), respetando el orden.



## Instalación

Se necesita JDK 17 o superior y Maven 3.6.3 o superior. Los pasos para Linux y Windows están en el [README de la APE 3](../README.md#instalación).

## Ejecución

### 1. Iniciar el backend

Desde `Unidad 1/APE3/Estacionamiento`:

Linux:

```bash
mvn spring-boot:run -Dmaven.test.skip=true
```

Windows (las comillas son necesarias en PowerShell):

```powershell
mvn spring-boot:run "-Dmaven.test.skip=true"
```

La opción `-Dmaven.test.skip=true` es necesaria porque el proyecto incluye una prueba, pero el `pom.xml` no declara la dependencia de pruebas de Spring Boot.

El servidor queda en `http://localhost:8080`. También se puede ejecutar la clase `EstacionamientoApplication.java` desde un IDE.

### 2. Abrir la interfaz

En otra terminal, desde la misma carpeta:

Linux:

```bash
xdg-open src/frontend/index.html
```

Windows:

```powershell
Invoke-Item src/frontend/index.html
```

Pulsa **Iniciar simulación**. La dirección del backend está en la constante `API` de `src/frontend/app.js`.

### 3. Probar sin la interfaz

Linux:

```bash
curl -X POST http://localhost:8080/api/estacionamiento/iniciar \
  -H "Content-Type: application/json" \
  -d '{"totalVehiculos": 10, "capacidad": 4}'
curl http://localhost:8080/api/estacionamiento/estado
```

Windows:

```powershell
Invoke-RestMethod -Method Post http://localhost:8080/api/estacionamiento/iniciar -ContentType 'application/json' -Body '{"totalVehiculos": 10, "capacidad": 4}'
Invoke-RestMethod http://localhost:8080/api/estacionamiento/estado
```

Para detener el servidor, presiona `Ctrl+C`.
