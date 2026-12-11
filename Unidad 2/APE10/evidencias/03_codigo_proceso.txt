/**
 * Proceso distribuido simulado.
 * Cada proceso tiene un identificador único, un estado (activo/inactivo) y
 * conoce al coordinador actual. También puede enviar y recibir mensajes.
 */
public class Proceso {
    private final int id;
    private boolean activo;
    private int coordinadorConocido;
    private boolean enEleccion;
    private boolean recibioOk;
    private int ronda;

    public Proceso(int id, boolean activo, int coordinadorConocido) {
        this.id = id;
        this.activo = activo;
        this.coordinadorConocido = coordinadorConocido;
    }

    public int getId() {
        return id;
    }

    public boolean isActivo() {
        return activo;
    }

    public void setActivo(boolean activo) {
        this.activo = activo;
    }

    public int getCoordinadorConocido() {
        return coordinadorConocido;
    }

    public void actualizarCoordinador(int idCoordinador) {
        this.coordinadorConocido = idCoordinador;
        this.enEleccion = false;
    }

    public boolean isEnEleccion() {
        return enEleccion;
    }

    public void terminarEleccion() {
        this.enEleccion = false;
    }

    public boolean isRecibioOk() {
        return recibioOk;
    }

    public int getRonda() {
        return ronda;
    }

    /**
     * Inicia una nueva ronda de elección y devuelve su número.
     */
    public int iniciarRonda() {
        this.enEleccion = true;
        this.recibioOk = false;
        this.ronda++;
        return this.ronda;
    }

    /**
     * Crea y registra un mensaje dirigido a otro proceso.
     * El envío se registra una sola vez; la entrega se programa en la simulación.
     */
    public Mensaje enviarMensaje(TipoMensaje tipo, Proceso destino, String detalle,
                                 RegistroMensajes registro, long tiempo) {
        Mensaje mensaje = new Mensaje(registro.siguienteSecuenciaMensaje(), tipo,
                this.id, destino.getId(), tiempo, detalle);
        registro.registrarEnvio(mensaje, destino.isActivo());
        return mensaje;
    }

    /**
     * Procesa la recepción de un mensaje. Un proceso inactivo no responde:
     * el mensaje se registra como descartado.
     */
    public void recibirMensaje(Mensaje mensaje, RegistroMensajes registro,
                               long tiempoRecepcion) {
        if (!activo) {
            registro.registrarDescarte(mensaje, tiempoRecepcion);
            return;
        }

        registro.registrarRecepcion(mensaje, tiempoRecepcion);

        if (mensaje.getTipo() == TipoMensaje.OK) {
            this.recibioOk = true;
        } else if (mensaje.getTipo() == TipoMensaje.COORDINATOR) {
            this.coordinadorConocido = mensaje.getEmisor();
            this.enEleccion = false;
        }
    }

    /**
     * Muestra el identificador, el estado y el coordinador conocido.
     */
    public void mostrarEstado() {
        System.out.printf("  P%-2d | %-8s | coordinador conocido: P%d%n",
                id, activo ? "ACTIVO" : "INACTIVO", coordinadorConocido);
    }
}
