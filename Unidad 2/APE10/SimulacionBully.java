import java.util.PriorityQueue;

/**
 * Simulación de una elección con el algoritmo Bully.
 *
 * Modelo de tiempo:
 *   - Cada mensaje tarda LATENCIA_MS en llegar al destinatario.
 *   - Cada proceso tarda PROCESAMIENTO_MS en reaccionar localmente.
 *   - Un proceso espera TIMEOUT_MS antes de autoproclamarse coordinador si
 *     no recibe ningún OK de un proceso superior.
 *
 * La simulación es dirigida por eventos y determinista: no hay pérdida de
 * mensajes ni fallas durante la elección. La falla del coordinador inicial
 * ocurre antes de comenzar la elección.
 */
public class SimulacionBully {
    public static final long LATENCIA_MS = 10;
    public static final long PROCESAMIENTO_MS = 2;
    public static final long TIMEOUT_MS = 3 * LATENCIA_MS + PROCESAMIENTO_MS;

    private final int numeroProcesos;
    private final Proceso[] procesos;
    private final int idCoordinadorInicial;
    private final int idIniciador;
    private final RegistroMensajes registro;
    private final PriorityQueue<Evento> eventos;

    private long reloj;
    private long ordenEvento;
    private long inicioEleccion = -1;
    private long tiempoAnuncio = -1;
    private long tiempoConvergencia = -1;
    private int nuevoCoordinador = -1;
    private int entregasCoordinadorPendientes;

    public SimulacionBully(int numeroProcesos, int idCoordinadorInicial,
                           int idIniciador) {
        if (numeroProcesos < 3) {
            throw new IllegalArgumentException("Se requieren al menos 3 procesos");
        }
        if (idCoordinadorInicial < 1 || idCoordinadorInicial > numeroProcesos) {
            throw new IllegalArgumentException("Coordinador inicial fuera de rango");
        }
        if (idIniciador < 1 || idIniciador > numeroProcesos) {
            throw new IllegalArgumentException("Proceso iniciador fuera de rango");
        }
        if (idIniciador == idCoordinadorInicial) {
            throw new IllegalArgumentException(
                    "El proceso iniciador no puede ser el coordinador que falla");
        }

        this.numeroProcesos = numeroProcesos;
        this.idCoordinadorInicial = idCoordinadorInicial;
        this.idIniciador = idIniciador;
        this.procesos = new Proceso[numeroProcesos + 1];
        this.registro = new RegistroMensajes();
        this.eventos = new PriorityQueue<>();

        for (int i = 1; i <= numeroProcesos; i++) {
            procesos[i] = new Proceso(i, true, idCoordinadorInicial);
        }
    }

    public ResultadoSimulacion ejecutar() {
        long inicioRealNs = System.nanoTime();

        registro.registrarSistema(0, "Configuración: " + numeroProcesos
                + " procesos; coordinador inicial P" + idCoordinadorInicial
                + "; proceso que detecta la falla P" + idIniciador + ".");

        Proceso coordinador = procesos[idCoordinadorInicial];
        coordinador.setActivo(false);
        registro.registrarSistema(0, "FALLA: se desactiva el coordinador P"
                + idCoordinadorInicial + ".");

        Proceso iniciador = procesos[idIniciador];
        if (!iniciador.isActivo()) {
            throw new IllegalStateException("El proceso iniciador está inactivo");
        }
        if (!coordinador.isActivo()) {
            registro.registrarSistema(0, "P" + idIniciador
                    + " no obtiene respuesta de P" + idCoordinadorInicial
                    + " y detecta la falla del coordinador.");
        }

        iniciarEleccion(iniciador);
        procesarEventos();

        long finRealNs = System.nanoTime();

        if (tiempoConvergencia < 0) {
            long fin = tiempoAnuncio >= 0 ? tiempoAnuncio : reloj;
            tiempoConvergencia = fin - inicioEleccion;
        }

        int activos = contarActivos();
        int mayorActivo = buscarMayorActivo();
        boolean correcta = nuevoCoordinador == mayorActivo;

        return new ResultadoSimulacion(numeroProcesos, activos,
                idCoordinadorInicial, nuevoCoordinador,
                registro.contar(TipoMensaje.ELECTION),
                registro.contar(TipoMensaje.OK),
                registro.contar(TipoMensaje.COORDINATOR),
                tiempoAnuncio - inicioEleccion,
                tiempoConvergencia,
                (finRealNs - inicioRealNs) / 1_000_000.0,
                correcta);
    }

    public RegistroMensajes getRegistro() {
        return registro;
    }

    public void imprimirEstado(String titulo) {
        System.out.println();
        System.out.println(titulo);
        for (int i = 1; i <= numeroProcesos; i++) {
            procesos[i].mostrarEstado();
        }
    }

    private void procesarEventos() {
        while (!eventos.isEmpty()) {
            Evento evento = eventos.poll();
            reloj = evento.tiempo;

            if (evento.tipo == TipoEvento.ENTREGA) {
                entregar(evento.mensaje);
            } else if (evento.tipo == TipoEvento.INICIO_ELECCION) {
                iniciarEleccion(evento.proceso);
            } else if (evento.tipo == TipoEvento.TIMEOUT_ELECCION) {
                procesarTimeout(evento);
            }
        }
    }

    /**
     * Inicia una elección desde un proceso: envía ELECTION a todos los
     * procesos con identificador superior (estén activos o no) y programa
     * un timeout para esperar los OK.
     */
    private void iniciarEleccion(Proceso proceso) {
        if (!proceso.isActivo() || proceso.isEnEleccion()) {
            return;
        }

        int ronda = proceso.iniciarRonda();
        if (inicioEleccion < 0) {
            inicioEleccion = reloj;
        }

        registro.registrarSistema(reloj, "P" + proceso.getId()
                + " inicia elección (ronda " + ronda + ").");

        for (int i = proceso.getId() + 1; i <= numeroProcesos; i++) {
            Proceso superior = procesos[i];
            Mensaje mensaje = proceso.enviarMensaje(TipoMensaje.ELECTION,
                    superior, "P" + proceso.getId() + " consulta a P" + i,
                    registro, reloj);

            if (superior.isActivo()) {
                programarEntrega(mensaje, reloj + LATENCIA_MS);
            }
        }

        programarTimeout(proceso, ronda, reloj + TIMEOUT_MS);
    }

    private void entregar(Mensaje mensaje) {
        Proceso destino = procesos[mensaje.getReceptor()];
        Proceso emisor = procesos[mensaje.getEmisor()];

        if (!destino.isActivo()) {
            registro.registrarDescarte(mensaje, reloj);
            if (mensaje.getTipo() == TipoMensaje.COORDINATOR
                    && entregasCoordinadorPendientes > 0) {
                entregasCoordinadorPendientes--;
            }
            return;
        }

        destino.recibirMensaje(mensaje, registro, reloj);

        if (mensaje.getTipo() == TipoMensaje.ELECTION) {
            procesarElection(emisor, destino);
        } else if (mensaje.getTipo() == TipoMensaje.COORDINATOR) {
            entregasCoordinadorPendientes--;
            if (entregasCoordinadorPendientes == 0) {
                tiempoConvergencia = reloj - inicioEleccion;
            }
        }
    }

    /**
     * Un proceso activo que recibe ELECTION de un proceso inferior responde
     * OK e inicia su propia elección hacia los procesos con ID superior.
     */
    private void procesarElection(Proceso emisor, Proceso destino) {
        if (!emisor.isActivo() || emisor.getId() >= destino.getId()) {
            return;
        }

        Mensaje ok = destino.enviarMensaje(TipoMensaje.OK, emisor,
                "P" + destino.getId() + " responde OK a P" + emisor.getId(),
                registro, reloj);
        programarEntrega(ok, reloj + LATENCIA_MS);

        if (!destino.isEnEleccion()) {
            programarInicioEleccion(destino, reloj + PROCESAMIENTO_MS);
        }
    }

    private void procesarTimeout(Evento evento) {
        Proceso proceso = evento.proceso;

        if (!proceso.isActivo() || !proceso.isEnEleccion()
                || proceso.getRonda() != evento.ronda) {
            return;
        }

        if (!proceso.isRecibioOk()) {
            autoproclamar(proceso);
        }
    }

    /**
     * El proceso activo de mayor ID que no recibe OK se autoproclama
     * coordinador y difunde COORDINATOR a todos los procesos inferiores.
     */
    private void autoproclamar(Proceso proceso) {
        proceso.actualizarCoordinador(proceso.getId());
        nuevoCoordinador = proceso.getId();
        tiempoAnuncio = reloj;

        registro.registrarSistema(reloj, "P" + proceso.getId()
                + " no recibe OK de ningún proceso superior activo y se "
                + "autoproclama coordinador.");

        for (int i = 1; i < proceso.getId(); i++) {
            Proceso inferior = procesos[i];
            Mensaje mensaje = proceso.enviarMensaje(TipoMensaje.COORDINATOR,
                    inferior, "P" + proceso.getId() + " anuncia COORDINATOR a P" + i,
                    registro, reloj);

            if (inferior.isActivo()) {
                entregasCoordinadorPendientes++;
                programarEntrega(mensaje, reloj + LATENCIA_MS);
            }
        }

        if (entregasCoordinadorPendientes == 0) {
            tiempoConvergencia = reloj - inicioEleccion;
        }
    }

    private int contarActivos() {
        int activos = 0;
        for (int i = 1; i <= numeroProcesos; i++) {
            if (procesos[i].isActivo()) {
                activos++;
            }
        }
        return activos;
    }

    private int buscarMayorActivo() {
        for (int i = numeroProcesos; i >= 1; i--) {
            if (procesos[i].isActivo()) {
                return i;
            }
        }
        return -1;
    }

    private void programarEntrega(Mensaje mensaje, long tiempo) {
        eventos.add(new Evento(tiempo, ++ordenEvento, TipoEvento.ENTREGA,
                procesos[mensaje.getReceptor()], mensaje, 0));
    }

    private void programarInicioEleccion(Proceso proceso, long tiempo) {
        eventos.add(new Evento(tiempo, ++ordenEvento, TipoEvento.INICIO_ELECCION,
                proceso, null, 0));
    }

    private void programarTimeout(Proceso proceso, int ronda, long tiempo) {
        eventos.add(new Evento(tiempo, ++ordenEvento, TipoEvento.TIMEOUT_ELECCION,
                proceso, null, ronda));
    }

    private enum TipoEvento {
        ENTREGA,
        INICIO_ELECCION,
        TIMEOUT_ELECCION
    }

    /**
     * Evento de la cola de prioridad. Se ordena por tiempo y, en caso de
     * empate, por orden de creación para que la simulación sea determinista.
     */
    private static class Evento implements Comparable<Evento> {
        private final long tiempo;
        private final long orden;
        private final TipoEvento tipo;
        private final Proceso proceso;
        private final Mensaje mensaje;
        private final int ronda;

        private Evento(long tiempo, long orden, TipoEvento tipo,
                       Proceso proceso, Mensaje mensaje, int ronda) {
            this.tiempo = tiempo;
            this.orden = orden;
            this.tipo = tipo;
            this.proceso = proceso;
            this.mensaje = mensaje;
            this.ronda = ronda;
        }

        @Override
        public int compareTo(Evento otro) {
            int comparacion = Long.compare(tiempo, otro.tiempo);
            if (comparacion != 0) {
                return comparacion;
            }
            return Long.compare(orden, otro.orden);
        }
    }
}
