/**
 * Representa un mensaje enviado entre dos procesos.
 * La secuencia permite identificar cada transmisión dentro de una simulación.
 */
public class Mensaje {
    private final long secuencia;
    private final TipoMensaje tipo;
    private final int emisor;
    private final int receptor;
    private final long tiempoEnvio;
    private final String detalle;

    public Mensaje(long secuencia, TipoMensaje tipo, int emisor, int receptor,
                   long tiempoEnvio, String detalle) {
        this.secuencia = secuencia;
        this.tipo = tipo;
        this.emisor = emisor;
        this.receptor = receptor;
        this.tiempoEnvio = tiempoEnvio;
        this.detalle = detalle;
    }

    public long getSecuencia() {
        return secuencia;
    }

    public TipoMensaje getTipo() {
        return tipo;
    }

    public int getEmisor() {
        return emisor;
    }

    public int getReceptor() {
        return receptor;
    }

    public long getTiempoEnvio() {
        return tiempoEnvio;
    }

    public String getDetalle() {
        return detalle;
    }
}
