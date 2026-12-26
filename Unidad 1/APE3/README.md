# APE 3 — Sincronización de procesos

[← Volver al portafolio](../../README.md)

## En qué se basa la práctica

La práctica resuelve problemas clásicos de concurrencia con hilos en Java: exclusión mutua, semáforos contadores, productor-consumidor y orden de ejecución entre procesos. Fue un trabajo grupal.

- **Informe:** [`U1_APE3_Grupo2.pdf`](U1_APE3_Grupo2.pdf)

## Ejercicios

| Ejercicio | Tema | Código |
|---|---|---|
| 1. Estacionamiento | Semáforo contador | [`Estacionamiento`](Estacionamiento/README.md) |
| 2. Cajero automático | Exclusión mutua | [Repositorio de Josue Asanza](https://github.com/Josue082004/Sistemas-Distribuidos), según el informe |
| 3. Fábrica de ensamblaje | Productor-consumidor | [`Producto-Consumidor`](Producto-Consumidor/README.md) |
| 4. Cruce de vehículos | Una sola dirección activa | [`Puente`](Puente/README.md) |
| 5. Centro de impresión | Orden entre procesos | Descrito en el informe |

## Instalación en Linux

Los tres proyectos necesitan JDK 17 o superior y Maven 3.6.3 o superior. En Debian o Ubuntu:

```bash
sudo apt update
sudo apt install -y git openjdk-17-jdk maven
java -version
mvn -version
```

Si tu distribución no ofrece `openjdk-17-jdk`, instala `openjdk-21-jdk`.

```bash
git clone https://github.com/Aree17/Sistemas-Distribuidos.git
cd "Sistemas-Distribuidos/Unidad 1/APE3"
```

La primera ejecución de Maven necesita Internet para descargar las dependencias.

## Ejecución

| Proyecto | Puerto | Interfaz |
|---|---|---|
| Estacionamiento | 8080 | Archivo `src/frontend/index.html` |
| Producto-Consumidor | 8080 | <http://localhost:8080> |
| Puente | 8082 | Archivo `src/frontend/index.html` |

Los pasos están en el README de cada proyecto. `Estacionamiento` y `Producto-Consumidor` usan el mismo puerto, así que no se pueden ejecutar a la vez.
