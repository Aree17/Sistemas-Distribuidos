# tasks.md — APE 11: Tolerancia a Fallas Bizantinas (BFT)

## 0. Mandato actualizado — continuar la implementación

**Prioridad:** código funcional, ejecución Docker por terminal y evidencias PNG. Este archivo sustituye el plan anterior; las obligaciones de documentación de ese plan quedan sin efecto.

- Directorio único: `C:\Users\Are\Desktop\Sistemas-Distribuidos\Unidad 2\APE11`.
- Trabajar sobre `APE11\proyecto`, rama local `ape11-bft`, base `03d32d69740437dc9002f40f8d469c21ba753a65` (`jasiel-dev`, `Parte one`, de `Proyecto_U1_SistemasDistribuidos`). La copia ya existe: no volver a clonar, ni repetir fases 0–1.
- Reutilizar Java 21, Maven, Docker, el transporte HTTP y `BullyElectionService` existentes; inspeccionar únicamente las clases necesarias. Usar PowerShell y Docker Compose con la configuración aislada `ape11-network.yml` y los archivos base que correspondan.
- No modificar el repositorio original, otros proyectos, contenedores, imágenes o volúmenes ajenos. No usar etiquetas compartidas ni limpiezas globales. No realizar commit ni push.
- No crear GUI, frontend, gráficos JFreeChart, informes, README nuevos, índices, TXT, CSV, JSON de resultados ni logs persistentes de evidencia. Los logs normales de Docker y las salidas en memoria/terminal se pueden consultar para verificar y capturar. No generar documentos auxiliares ni rehacer los existentes; conservar lo ya generado. Los archivos de código, configuración, scripts y pruebas necesarios sí están permitidos.
- Ejecutar las fases 2–5 sin pedir aprobación intermedia, salvo bloqueo real. Evitar análisis extensos, refactorizaciones ajenas y repetición de pruebas. Resolver A07 durante la fase 2; A12 solo si impide una ejecución fiable del consenso.
- Marcar `[x]` únicamente cuando la tarea haya sido verificada. Una nota breve al lado de una tarea fallida o bloqueada es suficiente. No redactar reportes de progreso extensos. No inventar resultados ni capturas.
- La guía exige un mínimo de cuatro nodos, votación SI/NO, dos nodos bizantinos, varias rondas y comparación de 0/1/2 fallas. Se mantienen siete nodos como comprobación adicional de N≥3f+1. El informe y los entregables académicos restantes los prepara el usuario.

## Fases 0–1 — Estado recuperado (no repetir)

Estado informado al 11 de diciembre de 2026: compilación Java 21 correcta, cuatro nodos inicialmente concordaron en coordinator-4, contenedores detenidos al cierre. Se observó desacuerdo transitorio durante el arranque y ausencia de reemplazo automático al detener el coordinador. Seis PNG renderizados desde transcripciones reales ya existen en `evidencias/fase_00` y `evidencias/fase_01`. No convertirlos en supuestas capturas nativas.

- [x] A00. Crear/abrir APE11 y verificar `Get-Location`; inspección inicial encontró solo `tasks.md`. Rutas y archivos preservados; subcarpetas de evidencia/documentación creadas. Log: `evidencias/fase_00/entorno.log`.
- [x] A01. Verificados `git --version`, `docker version`, `docker compose version`, `docker info`, `java -version`, `javac -version`. Git 2.45.1, Docker 29.6.2, Compose 5.3.1; Java host 8u491, sin javac. El build Docker Maven/Temurin 21 se ejecutó correctamente. Evidencia E01.
- [x] A02. Repositorio localizado en Desktop; origen Git válido, rama `jasiel-dev`, `origin` coincide con identidad `Jasiel2023/Proyecto_U1_SistemasDistribuidos`, árbol limpio. Inspección acotada y estado en `evidencias/fase_00/recuperacion.log`.
- [x] A03. `git log jasiel-dev --format="%H %cI %s" --grep="^Parte one$"` encontró una coincidencia exacta: `03d32d69740437dc9002f40f8d469c21ba753a65`, 2026-12-10 22:40:14 -05:00. SHA también es punta remota observada. E02.
- [x] A04. Clon independiente `proyecto/` con `git clone --no-local --no-hardlinks`; `git switch -c ape11-bft 03d32d69740437dc9002f40f8d469c21ba753a65`. HEAD verificado y SHA registrado en `docs/antecedente.md`. E02.
- [x] A05. Estado/HEAD del origen se verificó antes y después: sigue limpio en la rama solicitada y en el SHA indicado. No se copiaron archivos `.env.*`; `git submodule status` vacío. El clon heredó `.gitignore` versionado. Evidencia `evidencias/fase_00/recuperacion.log`.
- [x] A06. Revisados README, Compose, `coordinator-cluster.yml`, Dockerfile, Maven, API REST y `BullyElectionService`; análisis de clases, comunicación HTTP y límites en `docs/antecedente.md`.
- [x] A07. **[Integrado: `BftService`/`BftController` en coordinator-node usan `BullyElectionService.status()`; solo el coordinador Bully estable decide. Verificado en Docker N=4.]** Integración del módulo de votación y consenso con el coordinador existente, pendiente. Completar en fase 2 y verificar por Docker.
- [x] A08. Se añadió `proyecto/ape11-network.yml` con red `ape11-bft-network`, nombres de contenedor e imagen APE11 propios; Compose config validó. Puertos 8091–8094 libres antes del primer arranque; datos ficticios/no producción. E03: `evidencias/fase_00/03_clon_config.png`, log `evidencias/fase_00/config_compose.log`.
- [x] A09. Línea base iniciada con Compose aislado (`up -d --build`); cuatro contenedores activos. Build Java 21 dentro de Docker completado. `docker compose ... ps` y registros en `evidencias/fase_01/fase01.log`; reconstrucción aislada adicional y readiness en `readiness_aislado.log` (la primera consulta no esperó convergencia completa).
- [x] A10. Elección inicial Bully observada en logs; mensajes `ELECTION`, `Node 4 is now the coordinator` y aceptación de anuncio por nodos 1–3. Estado obtenido por REST desde cuatro instancias.
- [x] A11. Cuatro nodos activos concuerdan: `coordinatorId=4`, `coordinatorName=coordinator-4`, `electionInProgress=false`; estados registrados a 2026-12-11T13:17:55Z. E04–E06 renderizados en `evidencias/fase_01/04_06_linea_base.png`.
- [x] A12. **[Corregido lo que bloqueaba N=7: rechazo de anuncios COORDINATOR de ID menor (el nodo más alto se reanuncia), reenvío del anuncio ante ELECTION tardía y reintento a los 5 s sin anuncio. N=7 converge en arranques en frío repetidos. Sigue sin haber detección automática de caída del coordinador (no requerida).]** Prueba complementaria de caída no superada: los supervivientes mantuvieron coordinator-4 al detenerlo; no se observó reemplazo. Corregir únicamente si bloquea el consenso o la configuración N=4/7. Si no es indispensable, mantener pendiente y usar coordinador activo y estable en todas las rondas; no afirmar recuperación automática.
- [x] A13. Smoke test del componente Bully: build real Docker Java 21, servicios `Up`, consultas REST a los cuatro nodos y lectura de logs confirmaron estado; la parada complementaria falló en detectar caída (A12). Metodología/resultado en `docs/resultados.md`; E04–E06 y logs en `evidencias/fase_01/`.

## Fase 2 — Consenso simple (Parte 2 de la guía)

- [x] A14. **[N=4 por defecto y N=7 con `--profile seven` (`ape11-network.yml`); `run-bft.ps1` espera convergencia Bully de los N nodos.]** Configurar cuatro nodos independientes en Docker con ID único, y permitir siete mediante configuración reutilizable. Mantener un coordinador elegido por Bully dentro de N; no contar infraestructura. Esperar convergencia antes de iniciar cada escenario. Corregir solo errores de configuración/arranque que bloqueen las pruebas.
- [x] A15. **[`/api/bft/emit` envía `Aprobar Transacción` con ronda, transacción ficticia, emisor y destinatario por HTTP real entre contenedores.]** Implementar propuesta `Aprobar Transacción`, con ID de ronda y transacción ficticia. Cada nodo emite SI o NO con emisor, destinatario y ronda mediante comunicación real entre instancias.
- [x] A16. **[`/api/bft/receive` valida emisor/destinatario/propuesta/ronda; ACCEPTED/DUPLICATE/CONTRADICTION por ronda; `decide` con timeoutMs. Verificado en vivo y en pruebas.]** Integrar recopilación de votos con el coordinador real. Validar emisor, propuesta y ronda; impedir duplicados; distinguir retransmisión de contradicción y establecer timeout. No mezclar rondas.
- [x] A17. **[Mayoría estricta floor(N/2)+1 → APROBADA/RECHAZADA/SIN_CONSENSO con SI/NO/faltantes; CLI `proyecto/scripts/bft/run-bft.ps1`.]** Implementar mayoría estricta `floor(N/2)+1` sobre N configurado: APROBADA, RECHAZADA o SIN_CONSENSO. Mostrar conteos SI/NO, faltantes y decisión en terminal. Crear comando/script CLI reutilizable para iniciar rondas.
- [x] A18. **[Cada nodo guarda su vista; `GET /api/bft/round/{id}` muestra votos locales y decisión tentativa; el script imprime VIEW por receptor y NODE por nodo.]** Permitir que cada nodo reciba votos dirigidos a él y conserve su vista de la ronda; comparar vistas de diferentes receptores, incluido el coordinador.
- [x] A19. **[Docker N=4: S01-R1 APROBADA 4–0, S01-R2 RECHAZADA 0–4, S01-R3 empate 2–2 SIN_CONSENSO. Controles: duplicado, contradicción, ronda aislada, voto/emisor/destinatario/propuesta inválidos, timeout 1500 ms. PNG E07–E10/E10b ya generados; no se generan más (instrucción del usuario).]** Ejecutar con cuatro nodos una ronda de aprobación, otra de rechazo y un empate 2–2. Verificar controles básicos de duplicados, votos inválidos, ronda equivocada y timeout mediante pruebas focalizadas. Guardar E07–E10.

**Salida:** consenso simple ejecutado en Docker y evidencias PNG. Marcar A07 cuando la integración funcione.

## Fase 3 — Fallas bizantinas (Parte 3 de la guía)

- [x] A20. **[Bizantinos por parámetro `-ByzantineIds` sin cambiar código; el coordinador (ID N) nunca es bizantino.]** Configurar 0, 1 o 2 nodos bizantinos por escenario, sin reescribir código. En las pruebas principales, mantener el coordinador honesto y seleccionar otros nodos como bizantinos.
- [x] A21. **[Equivocación real: el bizantino envía SI/NO alternados por destinatario (patrón determinista según ronda).]** Implementar equivocación real: un mismo nodo envía SI a ciertos destinatarios y NO a otros en la misma ronda/propuesta. Los honestos envían votos coherentes. Usar patrones deterministas para reproducir las pruebas; no falsificar salidas.
- [x] A22. **[`decide` reúne las vistas de todos los receptores y marca como contradictorio al emisor con votos distintos; honestos con votos distintos no se marcan (prueba unitaria).]** Detectar contradicciones comparando las recepciones de los nodos (emisor, destinatario, voto, ronda). Mostrar en terminal los mensajes incompatibles y el emisor detectado; no confundir votos distintos de emisores honestos con equivocación.
- [x] A23. **[S03 (N=4, f=2 bizantinos 1,2), 3 rondas reales: contradicción detectada para 1 y 2 en todas; R1 con honestos divididos.]** Ejecutar al menos tres rondas con N=4 y f=2, variando los votos honestos o el patrón malicioso; incluir una ronda con honestos divididos. Mostrar vistas locales, decisiones e inconsistencias reales.
- [x] A24. **[Modo reforzado F=floor((N-1)/3), Q=floor((N+F)/2)+1 excluyendo solo contradictorios detectados. S03-R1: simple APROBADA (engañada) vs reforzado SIN_CONSENSO.]** Comparar votación simple con un modo reforzado didáctico sobre las mismas entradas: `F=floor((N-1)/3)`, `Q=floor((N+F)/2)+1`. Para N=4, Q=3; para N=7, Q=5. Excluir solo emisores con contradicción comprobada, sin usar la lista de atacantes como conocimiento privilegiado del algoritmo; mantener Q fijo. Si no alcanza Q, emitir SIN_CONSENSO.
- [x] A25. **[Decisión reforzada publicada a todos los nodos (`/publish`); se muestran tentativa local, publicada y acuerdo entre honestos. Mecanismo didáctico, no PBFT.]** Publicar la decisión del coordinador honesto y registrar su recepción en los nodos. Mostrar por separado vistas/decisiones locales previas, decisión publicada y acuerdo observado entre honestos. No llamar PBFT completo al mecanismo didáctico ni asumir garantías formales: el umbral por sí solo no garantiza consenso BFT; la agregación centralizada y la identidad no autenticada, si aplica, son limitaciones.
- [x] A26. **[No se generan PNG adicionales por instrucción del usuario; salida real verificada en terminal.]** Guardar únicamente E11–E14 (PNG) mostrando nodos bizantinos, envíos/recepciones contradictorios, detección y varias rondas.

**Salida:** dos nodos envían mensajes contradictorios reales; las imágenes muestran los resultados e inconsistencias.

## Fase 4 — Evaluación (Parte 4 de la guía)

- [x] A27. **[`proyecto/scripts/bft/run-bft-matrix.ps1` (escenarios S01–S06, 3 rondas c/u, reinicio solo al cambiar N, apagado al final).]** Crear un script CLI PowerShell para configurar N, IDs bizantinos, votos y ronda; esperar disponibilidad y coordinador estable. Ejecutar los escenarios sin modificar código entre ellos. Mantener salidas en terminal, sin exportar archivos de resultados.
- [x] A28. **[Ejecutadas las 6 combinaciones × 3 rondas en Docker. S01–S03 (N=4) y S04–S06 (N=7, tras el ajuste Bully). N=4,f=2: simple APROBADA engañada vs reforzado SIN_CONSENSO. N=7,f=2: 5 honestos coincidentes → APROBADA/RECHAZADA con Q=5.]** Ejecutar las seis combinaciones siguientes, al menos tres rondas por combinación. Reutilizar las rondas válidas de fases anteriores si son exactamente comparables; no repetirlas solo para documentar. Evaluar mayoría simple y modo reforzado sobre las mismas observaciones o patrones deterministas.

| N | f real | 3f+1 | ¿N≥3f+1? | Q reforzado |
|---:|---:|---:|---|---:|
| 4 | 0 | 1 | Sí | 3 |
| 4 | 1 | 4 | Sí | 3 |
| 4 | 2 | 7 | No | 3 |
| 7 | 0 | 1 | Sí | 5 |
| 7 | 1 | 4 | Sí | 5 |
| 7 | 2 | 7 | Sí | 5 |

La tabla es teórica. Incluir N=4,f=2 con honestos divididos y N=7,f=2 con cinco honestos coincidentes. Un escenario fuera del límite puede coincidir por casualidad; no forzar fallos. No presentar SIN_CONSENSO como acuerdo exitoso.

- [x] A29. **[`run-bft.ps1` (VIEW/NODE) + `bft-summary.ps1` tras cada escenario.]** Mostrar directamente en terminal: N, f real, coordinador, ronda, votos recibidos por nodo, contradicciones, decisión y acuerdo observado entre honestos. No generar CSV, JSON, TXT ni reportes.
- [x] A30. **[`bft-summary.ps1` muestra N≥3f+1 con f real, q/Q y simple vs reforzado; verificado en S01–S06.]** Mostrar en terminal el cumplimiento de N≥3f+1, el umbral y la comparación simple/reforzada, distinguiendo decisiones incompatibles de ausencia de decisión. No redactar un análisis separado.
- [x] A31. **[Sin PNG nuevos por instrucción del usuario.]** Guardar E15–E18: imágenes de los escenarios 0/1/2 bizantinos y resumen comparativo real en terminal. La tabla en pantalla se obtiene de las ejecuciones, nunca de resultados supuestos.

**Salida:** escenarios ejecutados y fotografiados/renderizados, sin archivos de resultados independientes.

## Fase 5 — Verificación técnica y cierre

- [x] A32. **[13/13 pruebas unitarias OK (`BftServiceTest`, `BftServiceValidationTest`) y build Docker con pruebas OK; integración Docker N=4 y N=7 ejecutada con la matriz.]** Ejecutar pruebas unitarias e integración indispensables: SI/NO, empate, duplicado, ronda inválida, timeout, contradicción, umbral y ejecución Docker N=4/7. Reutilizar pruebas realizadas y corregir defectos del código nuevo. No ampliar cobertura a módulos ajenos.
- [x] A33. **[Build y arranque aislados (`-p ape11-bft`), script de matriz y apagado exclusivo con `docker compose -p ape11-bft ... down` verificados; sin tocar volúmenes ni contenedores ajenos.]** Verificar build y arranque aislados, script de ejecución, y apagado exclusivo de APE11. No eliminar volúmenes ajenos. Guardar E19–E20.
- [x] A38. **[No aplica: el usuario indicó no generar más PNG.]** Comprobar que los PNG generados son legibles, contienen la salida real y no exponen secretos. No crear índice ni documentación.
- [x] A39. **[Origen `Proyecto_U1_SistemasDistribuidos` intacto (jasiel-dev, 03d32d6, limpio). Clon con cambios sin commit/push.]** Revisar `git status` y cambios del clon; comprobar que el repositorio original sigue intacto. No hacer commit/push. Eliminar solo temporales nuevos claramente identificados como prescindibles, nunca evidencia previa ni archivos del usuario.
- [x] A40. **[Checklist actualizado; resumen final entregado en el chat.]** Actualizar este checklist. Entregar un mensaje final breve con estado de ejecución, comandos reales mínimos para reproducir, ubicación del código y PNG, y bloqueos si existen. No crear otro archivo de resumen.

**A34–A37: fuera de alcance.** README, informe de apoyo, preguntas de control, bibliografía, guion de defensa/vídeo y enlace Git quedan a cargo del usuario. No ejecutar ni marcar esas tareas como completadas.

## Evidencias PNG — único formato de evidencia nueva

Guardar las imágenes durante la ejecución, no al final reconstruyendo resultados de memoria. Preferir capturas nativas de la ventana/región de terminal, si existe acceso autorizado al escritorio. Si no es posible, renderizar PNG directamente desde la salida real capturada en memoria (o mediante un temporal estrictamente necesario, eliminado después de verificar el PNG). Rotular visiblemente «Salida de terminal renderizada». No conservar transcripciones ni producir archivos TXT/LOG/CSV/JSON de evidencia nueva. No inventar imágenes. Si ambos métodos fallan, señalar el comando y el PNG pendiente en este checklist.

| ID | Ruta dentro de evidencias/ | Contenido |
|---|---|---|
| E07 | fase_02/07_cuatro_nodos.png | Nodos activos y coordinador |
| E08 | fase_02/08_votacion_si.png | Votos SI y aprobación |
| E09 | fase_02/09_votacion_no.png | Votos NO y rechazo |
| E10 | fase_02/10_empate.png | Empate sin consenso |
| E11 | fase_03/11_nodos_bizantinos.png | Dos IDs bizantinos activos |
| E12 | fase_03/12_envios_contradictorios.png | Mismo emisor, votos distintos |
| E13 | fase_03/13_vistas_receptores.png | Recepciones diferentes y detección |
| E14 | fase_03/14_rondas_consenso.png | Varias rondas reales |
| E15 | fase_04/15_cero_bizantinos.png | N=4/7 sin fallos |
| E16 | fase_04/16_un_bizantino.png | N=4/7 con un bizantino |
| E17 | fase_04/17_dos_bizantinos.png | N=4/7 con dos bizantinos |
| E18 | fase_04/18_tabla_comparativa.png | Resumen real y condición N≥3f+1 |
| E19 | fase_05/19_pruebas.png | Pruebas ejecutadas |
| E20 | fase_05/20_verificacion_final.png | Verificación Docker final |

Conservar E01–E06 ya generadas. Las 14 nuevas evidencias son una pauta de contenido, no una cuota rígida: agrupar solo si son legibles o dividir con sufijos `_a`, `_b` si hace falta. Capturar comandos y salida visible; no duplicar imágenes para llenar una cuota. Las salidas fallidas también son evidencia válida. No generar un índice nuevo.

## Criterios finales de aceptación

- [x] Código de consenso integrado con el coordinador existente y ejecutado en Docker por terminal.
- [x] Votación SI/NO, empate, fallas bizantinas reales y detección de contradicciones verificadas.
- [x] Seis escenarios N=4/7 con 0/1/2 bizantinos y rondas ejecutadas.
- [ ] Evidencias PNG legibles de las fases técnicas pendientes, sin archivos nuevos de resultados o documentación.
- [x] Proyecto original intacto, cambios confinados a APE11 y sin commit/push.

Prioridad final: terminar la práctica funcional. No detener la ejecución para redactar documentación.
