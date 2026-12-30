# Metodología y preguntas de control

No se incluyen resultados observados; completar con evidencias de las cinco VMs.

## Secuencia
1. Preparar cinco invitados Linux headless en LAN privada 192.168.77.0/24 (o actualizar config), IP fija, SSH/host keys verificadas, reachability entre pares y Python 3.10+. Identificar interfaz/bridge. La sincronización automática se desactiva solo en invitados cuando la guía lo indique.
2. Desplegar y comprobar listeners; ejecutar por algoritmo con RUN_ID único. Capturar tráfico por puerto, guardar pcap y recopilar logs. No publicar datos/pcap sin autorización.
3. Medir Cristian con muestras TCP y UDP y repetir bajo jitter controlado dentro de VM; reportar RTT de app y, por separado, ACK RTT TCP. Berkeley debe incluir cinco relojes físicos deliberadamente desfasados y no usa UTC externo como referencia.
4. Verificar 15 envíos/recepciones Lamport, y dos vectores incomparables pc1/pc2 recibidos por pc3. Completar tablas y gráficas únicamente con mediciones exportadas.

Las pruebas de integración loopback con cinco nodos lógicos, puertos TCP efímeros independientes y reloj Berkeley simulado validan software y protocolo solamente. No simulan una LAN ni sustituyen pcap, resultados de cinco VMs o mediciones experimentales. Los scripts coordinados usan un canal de readiness/START separado del puerto de eventos para no consumir timestamps Lamport/vectoriales.

## Temas de preguntas de control (responder con evidencia/teoría)
1. Supuestos de latencia simétrica y error residual en Cristian.
2. Diferencia entre RTT de aplicación, RTT de captura y `tcp.analysis.ack_rtt`.
3. Por qué se usa reloj monótono para intervalos y no para comparar hosts.
4. Sesgo, compensación RTT/2 y normalización temporal en Berkeley.
5. Por qué el promedio de Berkeley y las correcciones no garantizan atomicidad.
6. Requisitos de orden causal para relojes de Lamport.
7. Por qué L(A)<L(B) no demuestra A→B (converso falso).
8. Regla de merge e incremento en vectores de tiempo.
9. Criterio componente a componente de causalidad/concurrencia; igualdad no es concurrencia.
10. Efectos de latencia/jitter y límites de generalizar de una sola corrida.

## Jitter manual solo dentro de VM
Registrar qdisc antes/después. Ejemplo documentado: `sudo tc qdisc add dev INTERFAZ root netem delay 50ms 10ms`; retirar: `sudo tc qdisc del dev INTERFAZ root`. Sustituir interfaz real; no ejecutar en host. Reiniciar los relojes únicamente siguiendo procedimiento autorizado del laboratorio; no asumir que NTP se reactivó.
