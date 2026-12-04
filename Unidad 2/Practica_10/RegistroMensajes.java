import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;

/**
 * Registro cronológico de mensajes y eventos de la simulación.
 * Los contadores de mensajes cuentan cada transmisión una sola vez, aunque
 * en el registro aparezcan el envío y la recepción correspondientes.
 */
public class RegistroMensajes {
    private final List<EventoRegistro> eventos = new ArrayList<>();
    private final EnumMap<TipoMensaje, Integer> contadores = new EnumMap<>(TipoMensaje.class);
    private long secuenciaMensaje;
    private long secuenciaEvento;

    public RegistroMensajes() {
        for (TipoMensaje tipo : TipoMensaje.values()) {
            contadores.put(tipo, 0);
        }
    }

    public long siguienteSecuenciaMensaje() {
        return ++secuenciaMensaje;
    }

    public void registrarEnvio(Mensaje mensaje, boolean destinoActivo) {
        contadores.merge(mensaje.getTipo(), 1, Integer::sum);
        String detalle = destinoActivo
                ? mensaje.getDetalle()
                : mensaje.getDetalle() + " [destino inactivo: no habrá respuesta]";
        eventos.add(new EventoRegistro(++secuenciaEvento, mensaje.getTiempoEnvio(),
                "ENVÍO", mensaje, detalle));
    }

    public void registrarRecepcion(Mensaje mensaje, long tiempoRecepcion) {
        eventos.add(new EventoRegistro(++secuenciaEvento, tiempoRecepcion,
                "RECEPCIÓN", mensaje, "recibido y procesado"));
    }

    public void registrarDescarte(Mensaje mensaje, long tiempoRecepcion) {
        eventos.add(new EventoRegistro(++secuenciaEvento, tiempoRecepcion,
                "DESCARTE", mensaje, "el receptor está inactivo"));
    }

    public void registrarSistema(long tiempo, String detalle) {
        eventos.add(new EventoRegistro(++secuenciaEvento, tiempo,
                "SISTEMA", null, detalle));
    }

    public int contar(TipoMensaje tipo) {
        return contadores.get(tipo);
    }

    public int totalMensajes() {
        int total = 0;
        for (int valor : contadores.values()) {
            total += valor;
        }
        return total;
    }

    public void imprimirDetalle() {
        System.out.println();
        System.out.println("REGISTRO CRONOLÓGICO DE MENSAJES Y EVENTOS");
        System.out.printf("%-5s %-9s %-11s %-12s %-9s %-9s %s%n",
                "N.º", "Tiempo", "Evento", "Tipo", "Emisor", "Receptor", "Detalle");
        System.out.println("-".repeat(118));

        for (EventoRegistro evento : eventos) {
            if (evento.mensaje == null) {
                System.out.printf("%-5d %5d ms %-11s %-12s %-9s %-9s %s%n",
                        evento.orden, evento.tiempo, evento.accion, "-", "-", "-",
                        evento.detalle);
            } else {
                Mensaje mensaje = evento.mensaje;
                System.out.printf("%-5d %5d ms %-11s %-12s P%-8d P%-8d %s%n",
                        evento.orden, evento.tiempo, evento.accion,
                        mensaje.getTipo(), mensaje.getEmisor(), mensaje.getReceptor(),
                        evento.detalle);
            }
        }
        System.out.println("-".repeat(118));
    }

    public void imprimirResumen() {
        System.out.println();
        System.out.println("CONTEO DE MENSAJES (cada transmisión se cuenta una vez)");
        for (TipoMensaje tipo : TipoMensaje.values()) {
            System.out.printf("  %-12s %d%n", tipo, contar(tipo));
        }
        System.out.printf("  %-12s %d%n", "TOTAL", totalMensajes());
    }

    /**
     * Evento del registro. Puede ser un mensaje (envío, recepción o descarte)
     * o un evento del sistema (falla, detección, inicio de elección, etc.).
     */
    private static class EventoRegistro {
        private final long orden;
        private final long tiempo;
        private final String accion;
        private final Mensaje mensaje;
        private final String detalle;

        private EventoRegistro(long orden, long tiempo, String accion,
                               Mensaje mensaje, String detalle) {
            this.orden = orden;
            this.tiempo = tiempo;
            this.accion = accion;
            this.mensaje = mensaje;
            this.detalle = detalle;
        }
    }
}
