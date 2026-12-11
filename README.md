# Portafolio digital — Sistemas Distribuidos

Este repositorio reúne el portafolio digital de la asignatura **Sistemas Distribuidos**. Su propósito es organizar las prácticas, proyectos, código fuente y documentación desarrollados durante las tres unidades de la materia.

Cada actividad cuenta con su propia carpeta y documentación. Las instrucciones específicas de instalación, configuración y ejecución se encuentran en el README de la actividad correspondiente.

## Unidad 1

### APE 1 — Práctica 1 (documento)

Entrega documental de la primera práctica de la unidad, en formato PDF. No incluye código ejecutable.

- **Documento de la práctica:** [Unidad 1/APE 1/U1_Practica1.pdf](<Unidad 1/APE 1/U1_Practica1.pdf>)

### APE3 — Concurrencia y sincronización con Spring Boot

Tres simulaciones de problemas clásicos de concurrencia, cada una con backend Spring Boot (Java) y una interfaz web que muestra los eventos en tiempo real:

- **Estacionamiento:** estacionamiento de capacidad limitada controlado con un **semáforo contador** y un pool de hilos que representa a los vehículos.
- **Puente de dirección única:** vehículos en sentido Norte y Sur que nunca cruzan a la vez, resuelto con un **monitor** (`synchronized`, `wait()`/`notifyAll()`) y una política **anti-inanición**.
- **Productor-Consumidor (fábrica):** productores y consumidores configurables que comparten un almacén de capacidad 5, sincronizados con semáforos de espacios/elementos y un mutex; incluye `Dockerfile` y `docker-compose.yml`.

- **Código fuente:** [Unidad 1/APE3](<Unidad 1/APE3/>)
- **Instrucciones de instalación y ejecución:**
  - [README de Estacionamiento](<Unidad 1/APE3/Estacionamiento/README.md>)
  - [README de Puente](<Unidad 1/APE3/Puente/README.md>)
  - [README de Productor-Consumidor](<Unidad 1/APE3/Producto-Consumidor/README.md>)

### APE4 — Procesamiento distribuido con sockets, IPC y agente de IA

Un servidor central en Python genera una ráfaga de pedidos simultáneos que pasan por procesos comunicados con colas IPC (`multiprocessing`) —productor, procesador y gateway— y se envían por **sockets TCP** a nodos trabajadores (`worker.py`) en otras computadoras de la red. Un **agente de IA** (modelo servido con Ollama/Open WebUI) clasifica cada pedido como CRÍTICO o NORMAL para decidir su enrutamiento. Requiere configurar las IP de los workers y las variables de entorno del modelo.

- **Código fuente:** [Unidad 1/APE4](<Unidad 1/APE4/>)
- **Instrucciones de instalación y ejecución:** [README de APE4](<Unidad 1/APE4/README.md>)

### APE5 — Telemetría vehicular con MQTT y SQLite

Simuladores de sensores publican por **MQTT** (broker Mosquitto) datos de GPS, temperatura y combustible de varios vehículos, y pueden ejecutarse en distintas laptops apuntando a la IP del broker. Un suscriptor almacena las lecturas en una base **SQLite** (`telemetria.db`) y emite alertas de temperatura alta y combustible bajo. Los brokers se levantan con `docker-compose.yml`, que también incluye RabbitMQ aunque los scripts actuales no lo usan.

- **Código fuente:** [Unidad 1/APE5](<Unidad 1/APE5/>)
- **Instrucciones de instalación y ejecución:** [README de APE5](<Unidad 1/APE5/README.md>)

### APE6 — Mensajería distribuida con MQTT y RabbitMQ

Proyecto de monitoreo de una flota vehicular mediante sensores simulados que publican datos de ubicación GPS, temperatura y nivel de combustible utilizando MQTT. Un servicio puente en Python conecta esta mensajería con RabbitMQ, mientras una aplicación Spring Boot contiene consumidores para procesar los mensajes, reenviar alertas a una cola de notificaciones y exponer una API REST de consulta con respuestas de ejemplo.

La práctica aborda la comunicación asíncrona, la organización jerárquica de topics MQTT y la configuración de exchanges, colas y bindings en RabbitMQ. La ejecución distribuida contempla una computadora como servidor y otros equipos conectados mediante su dirección IP.

- **Código fuente y archivos del proyecto:** [Unidad 1/APE6](<Unidad 1/APE6/>)
- **Instrucciones de descarga, configuración y ejecución:** [README de APE6](<Unidad 1/APE6/README.md>)

Antes de ejecutar la práctica, consultar su README para instalar las dependencias, ajustar las direcciones IP a la red utilizada y seguir el orden de inicio de los componentes.

## Unidad 2

### APE9 — Exclusión mutua distribuida

Programa en Python (solo biblioteca estándar) que simula nodos como procesos independientes comunicados por paso de mensajes e implementa tres algoritmos de exclusión mutua: **servidor centralizado**, **Ricart y Agrawala** y **anillo de token**, además de un experimento de inanición. Al final de cada ejecución muestra los accesos por nodo, el número de mensajes y el máximo de nodos simultáneos en la sección crítica, comprobando que nunca se superponen.

- **Código fuente:** [Unidad 2/APE9](<Unidad 2/APE9/>)
- **Instrucciones de ejecución:** [README de APE9](<Unidad 2/APE9/README.md>)

### APE10 — Representación de procesos para el algoritmo Bully

Programa en Java que modela procesos distribuidos con un identificador y un estado (activo/inactivo) y muestra su estado en consola, como base para la elección de coordinador con el algoritmo **Bully**.

- **Código fuente:** [Unidad 2/APE10](<Unidad 2/APE10/>)
- **Instrucciones de compilación y ejecución:** [README de APE10](<Unidad 2/APE10/README.md>)

### APE11 — Tolerancia a fallas bizantinas (BFT)

Simulación de consenso con nodos bizantinos sobre el clúster de coordinadores del proyecto "Sistema de Votación en Tiempo Real". Cada nodo es un contenedor Docker (Spring Boot, Java 21) que se comunica por HTTP; el coordinador se elige con **Bully** y decide cada ronda de votación SI/NO de la propuesta `Aprobar Transacción`. Los nodos bizantinos envían **votos contradictorios** a distintos destinatarios, el sistema los **detecta** comparando lo recibido por cada nodo, y se compara la **mayoría simple** con un **modo reforzado** que excluye a los emisores contradictorios. Incluye escenarios con N=4 y N=7 nodos y 0, 1 o 2 bizantinos, verificando la condición **N ≥ 3f + 1**, todo ejecutable desde la consola con scripts de PowerShell.

- **Código fuente:** [Unidad 2/APE11/proyecto](<Unidad 2/APE11/proyecto/>) (scripts en `proyecto/scripts/bft/`)
- **Instrucciones de instalación y demostración en consola:** [README de APE11](<Unidad 2/APE11/README.md>)

## Unidad 3

Espacio reservado para las prácticas, proyectos y documentación de la tercera unidad. Se incorporarán sus enlaces conforme estén disponibles.

## Uso del repositorio

1. Seleccionar la unidad y la actividad que se desea consultar.
2. Abrir la carpeta del proyecto correspondiente.
3. Leer su README antes de instalar dependencias o ejecutar el código.
4. Seguir las instrucciones y comprobaciones específicas de esa actividad.
