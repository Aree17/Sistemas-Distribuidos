# APE10 — Representación de procesos para el algoritmo Bully

## Descripción

Programa en Java que modela un conjunto de **procesos distribuidos**, cada uno con un **identificador**
y un **estado** (activo o inactivo), y muestra su estado en consola. Es la base sobre la que se construye
la elección de coordinador con el **algoritmo Bully**, donde el proceso activo con el identificador más
alto se convierte en coordinador.

En esta versión se crean tres procesos: P1 y P2 activos y P3 inactivo.

## Estructura

| Archivo | Función |
|---|---|
| `Proceso.java` | Clase `Proceso` con `id`, estado `activo` y el método `mostrarEstado()`. |
| `PracticaBully.java` | Programa principal: crea los procesos y muestra el estado de cada uno. |

## Requisitos

- **JDK 8 o superior** (se necesita `javac`, no solo el JRE). Comprobar con:

```powershell
javac -version
```

## Compilación y ejecución

Desde la carpeta `Unidad 2/APE10`:

```powershell
javac PracticaBully.java Proceso.java
java PracticaBully
```

Salida esperada:

```
REPRESENTACION DE PROCESOS DISTRIBUIDOS
Proceso P1 | Estado: ACTIVO
Proceso P2 | Estado: ACTIVO
Proceso P3 | Estado: INACTIVO
```

### Alternativa sin JDK instalado (Docker)

```powershell
docker run --rm -v "${PWD}:/src:ro" eclipse-temurin:21-jdk sh -c "mkdir /out && javac -d /out /src/*.java && java -cp /out PracticaBully"
```

## Cómo modificar los procesos

En `PracticaBully.java` se pueden agregar procesos o cambiar su estado:

```java
Proceso[] procesos = {
    new Proceso(1, true),
    new Proceso(2, true),
    new Proceso(3, false),
    new Proceso(4, true)   // nuevo proceso activo
};
```

Los archivos `.class` generados al compilar no necesitan versionarse.
