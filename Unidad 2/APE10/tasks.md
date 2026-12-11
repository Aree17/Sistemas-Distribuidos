# Tasks --- Práctica 10: Algoritmo de Elección de Coordinador (Bully)

> **Asignatura:** Sistemas Distribuidos\
> **Práctica:** 10 --- Algoritmo Bully\
> **Objetivo:** Implementar y analizar la elección dinámica de un
> coordinador, simular su falla y estudiar los mensajes y el tiempo de
> recuperación.

> **Estado:** fases implementadas y verificadas en la carpeta
> `Unidad 2/Practica_10` (proyecto Java del algoritmo Bully). La ejecución
> completa está en `resultados.txt`, el informe en `informe.md` y las capturas
> en `evidencias/`.

## 1. Preparación del entorno

-   [x] Verificar que Java esté instalado y disponible.
    -   [x] Ejecutar `java -version`.
    -   [x] Ejecutar `javac -version`.
    -   [x] Registrar las versiones obtenidas.
-   [x] Crear la carpeta del proyecto `Practica_Bully`
    (en este repositorio: `Unidad 2/Practica_10`).
-   [x] Abrir el proyecto en Visual Studio Code o un editor equivalente.
-   [x] Crear los archivos/clases iniciales:
    -   [x] `Proceso.java`.
    -   [x] `PracticaBully.java`.
-   [x] Comprobar que el proyecto compila y se ejecuta desde la
    terminal.

## 2. Representación de procesos

-   [x] Implementar la clase `Proceso`.
-   [x] Asignar a cada proceso un identificador único.
-   [x] Incorporar el estado del proceso: activo o inactivo.
-   [x] Implementar una función o método que permita enviar/registrar
    mensajes.
-   [x] Implementar un método para consultar o mostrar los datos del
    proceso.
-   [x] Crear inicialmente cinco procesos: `P1`, `P2`, `P3`, `P4` y
    `P5`.
-   [x] Definir `P5` como coordinador inicial.
-   [x] Verificar que cada proceso se identifica correctamente y que su
    estado se muestra.

## 3. Implementación del algoritmo Bully

-   [x] Implementar el inicio de una elección desde un proceso que
    detecta la falla del coordinador.
-   [x] Hacer que el proceso iniciador envíe mensajes `ELECTION` a todos
    los procesos con identificador superior.
-   [x] Hacer que cada proceso superior que esté activo responda con un
    mensaje `OK`.
-   [x] Evitar que los procesos inactivos respondan como si estuvieran
    disponibles.
-   [x] Cuando un proceso activo recibe una elección de un proceso con
    menor ID, permitir que inicie su propia elección hacia los procesos
    con ID superior.
-   [x] Determinar como nuevo coordinador al proceso activo con el
    identificador más alto que complete la elección.
-   [x] Hacer que el nuevo coordinador anuncie su elección mediante el
    mensaje `COORDINATOR`.
-   [x] Actualizar el coordinador conocido por los procesos, de acuerdo
    con el anuncio recibido.
-   [x] Registrar cada mensaje enviado y recibido, indicando al menos:
    -   [x] Tipo de mensaje (`ELECTION`, `OK` o `COORDINATOR`).
    -   [x] Proceso emisor.
    -   [x] Proceso receptor o destinatarios.
    -   [x] Orden o momento en que ocurrió.

## 4. Simulación de la falla solicitada

-   [x] Iniciar la simulación con `P5` como coordinador.
-   [x] Desactivar el proceso coordinador `P5`.
-   [x] Hacer que `P2` detecte la falla del coordinador.
-   [x] Iniciar desde `P2` el procedimiento de elección.
-   [x] Comprobar que `P2` envía `ELECTION` a los procesos con ID
    superior.
-   [x] Comprobar que los procesos superiores que sigan activos
    contestan `OK`.
-   [x] Comprobar que el proceso activo con mayor ID inicia/continúa la
    elección según el algoritmo.
-   [x] Comprobar que el nuevo coordinador difunde `COORDINATOR`.
-   [x] Verificar que el nuevo coordinador sea el proceso activo con
    mayor identificador.
-   [x] Guardar el registro completo de los mensajes intercambiados.

## 5. Análisis de resultados

-   [x] Calcular la cantidad total de mensajes generados durante la
    elección.
-   [x] Desglosar, si es posible, el total por tipo: `ELECTION`, `OK` y
    `COORDINATOR`.
-   [x] Identificar y justificar cuál proceso fue elegido como nuevo
    coordinador.
-   [x] Medir el tiempo de convergencia de la elección.
-   [x] Definir claramente cómo se mide el tiempo (por ejemplo, desde el
    inicio de la elección hasta el anuncio `COORDINATOR`).
-   [x] Repetir la simulación con diferentes cantidades de procesos.
-   [x] Registrar para cada prueba la cantidad de procesos, el
    coordinador final, el número de mensajes y el tiempo de
    convergencia.
-   [x] Comparar los resultados obtenidos e identificar cómo cambia el
    costo de comunicación al aumentar el número de procesos.

### Tabla sugerida para las pruebas

  -------------------------------------------------------------------------
  Prueba            Número de Coordinador          Mensajes       Tiempo de
                     procesos final                 totales    convergencia
  ----------- --------------- ------------- --------------- ---------------
  1                         5                               

  2                                                         

  3                                                         
  -------------------------------------------------------------------------

## 6. Validación de los resultados esperados

-   [x] La elección selecciona correctamente un nuevo coordinador
    después de la falla.
-   [x] El coordinador elegido es el proceso activo con mayor ID.
-   [x] Se registra el intercambio de mensajes `ELECTION`, `OK` y
    `COORDINATOR`.
-   [x] Se puede determinar la cantidad de mensajes generados.
-   [x] Se puede analizar el tiempo de convergencia.
-   [x] Se comprende y explica el costo de comunicación del algoritmo.

## 7. Evidencias para el informe

-   [x] Captura de la verificación de `java -version` y
    `javac -version`.
-   [x] Captura de la carpeta del proyecto y sus archivos.
-   [x] Captura del código de la clase `Proceso`.
-   [x] Captura de la creación/representación de los cinco procesos y
    sus estados.
-   [x] Captura de la ejecución inicial con `P5` como coordinador.
-   [x] Captura de la desactivación de `P5` y la detección de la falla
    por `P2`.
-   [x] Captura del registro de mensajes `ELECTION`, `OK` y
    `COORDINATOR`.
-   [x] Captura que evidencie cuál proceso fue elegido como coordinador.
-   [x] Captura o tabla con los resultados de las pruebas con diferentes
    cantidades de procesos.

## 8. Informe y entrega

-   [x] Describir el objetivo de la práctica.
-   [x] Documentar el entorno y las herramientas utilizadas.
-   [x] Explicar la representación de los procesos y la implementación
    del algoritmo.
-   [x] Describir paso a paso la simulación de la falla del coordinador.
-   [x] Presentar el registro de mensajes intercambiados.
-   [x] Presentar los resultados del conteo de mensajes y del tiempo de
    convergencia.
-   [x] Comparar las ejecuciones con diferentes cantidades de procesos.
-   [x] Incluir las evidencias y explicar qué demuestra cada captura.
-   [x] Responder las preguntas de control:
    -   [x] ¿Cuál es el propósito del Algoritmo Bully?
    -   [x] ¿Qué condición debe cumplir un proceso para convertirse en
        coordinador?
    -   [x] ¿Qué mensajes intervienen en la elección?
    -   [x] ¿Qué ocurre si el proceso con mayor ID está activo?
    -   [x] ¿Cuál es la principal ventaja del Algoritmo Bully?
    -   [x] ¿Qué desventaja presenta en sistemas con muchos nodos?
    -   [x] ¿Cómo afecta una falla simultánea de varios procesos?
    -   [x] ¿Qué diferencia existe entre detección de fallas y elección
        de coordinador?
-   [x] Incluir la declaración de uso de inteligencia artificial, si
    corresponde, indicando de forma transparente el apoyo recibido.
-   [x] Incorporar la bibliografía utilizada.
-   [x] Revisar que el informe incluya todos los apartados y evidencias
    solicitados.

------------------------------------------------------------------------

## Criterio de finalización

La práctica estará lista cuando el programa permita representar los
cinco procesos, simular la caída de `P5`, iniciar la elección desde
`P2`, elegir al proceso activo de mayor ID, anunciarlo mediante
`COORDINATOR` y presentar evidencia cuantitativa del número de mensajes
y del tiempo de convergencia para diferentes cantidades de procesos.
