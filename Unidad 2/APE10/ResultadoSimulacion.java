/**
 * Resultado resumido de una simulación de elección Bully.
 */
public class ResultadoSimulacion {
    private final int numeroProcesos;
    private final int procesosActivos;
    private final int coordinadorInicial;
    private final int coordinadorFinal;
    private final int mensajesElection;
    private final int mensajesOk;
    private final int mensajesCoordinator;
    private final long tiempoAnuncioMs;
    private final long tiempoConvergenciaMs;
    private final double tiempoRealMs;
    private final boolean eleccionCorrecta;

    public ResultadoSimulacion(int numeroProcesos, int procesosActivos,
                               int coordinadorInicial, int coordinadorFinal,
                               int mensajesElection, int mensajesOk,
                               int mensajesCoordinator, long tiempoAnuncioMs,
                               long tiempoConvergenciaMs, double tiempoRealMs,
                               boolean eleccionCorrecta) {
        this.numeroProcesos = numeroProcesos;
        this.procesosActivos = procesosActivos;
        this.coordinadorInicial = coordinadorInicial;
        this.coordinadorFinal = coordinadorFinal;
        this.mensajesElection = mensajesElection;
        this.mensajesOk = mensajesOk;
        this.mensajesCoordinator = mensajesCoordinator;
        this.tiempoAnuncioMs = tiempoAnuncioMs;
        this.tiempoConvergenciaMs = tiempoConvergenciaMs;
        this.tiempoRealMs = tiempoRealMs;
        this.eleccionCorrecta = eleccionCorrecta;
    }

    public int getNumeroProcesos() {
        return numeroProcesos;
    }

    public int getProcesosActivos() {
        return procesosActivos;
    }

    public int getCoordinadorInicial() {
        return coordinadorInicial;
    }

    public int getCoordinadorFinal() {
        return coordinadorFinal;
    }

    public int getMensajesElection() {
        return mensajesElection;
    }

    public int getMensajesOk() {
        return mensajesOk;
    }

    public int getMensajesCoordinator() {
        return mensajesCoordinator;
    }

    public int getTotalMensajes() {
        return mensajesElection + mensajesOk + mensajesCoordinator;
    }

    public long getTiempoAnuncioMs() {
        return tiempoAnuncioMs;
    }

    public long getTiempoConvergenciaMs() {
        return tiempoConvergenciaMs;
    }

    public double getTiempoRealMs() {
        return tiempoRealMs;
    }

    public boolean isEleccionCorrecta() {
        return eleccionCorrecta;
    }
}
