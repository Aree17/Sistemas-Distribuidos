import java.util.Locale;

/**
 * Práctica 10: Algoritmo de elección de coordinador (Bully).
 *
 * Se simula el escenario solicitado:
 *   - Cinco procesos: P1, P2, P3, P4 y P5.
 *   - P5 es el coordinador inicial.
 *   - P5 falla y P2 detecta la falla.
 *   - P2 inicia la elección y el algoritmo elige al proceso activo de mayor ID.
 *
 * Además, se repite la elección con distintas cantidades de procesos para
 * comparar el costo de comunicación y el tiempo de convergencia.
 */
public class PracticaBully {
    public static void main(String[] args) {
        System.out.println("=".repeat(78));
        System.out.println(" PRÁCTICA 10 - ALGORITMO DE ELECCIÓN DE COORDINADOR (BULLY)");
        System.out.println("=".repeat(78));
        System.out.println();
        System.out.println("Escenario: 5 procesos (P1..P5), P5 es el coordinador inicial.");
        System.out.println("P5 falla, P2 detecta la falla e inicia la elección.");
        System.out.println();
        System.out.println("Modelo de tiempo simulado:");
        System.out.println("  Latencia de red por mensaje: "
                + SimulacionBully.LATENCIA_MS + " ms");
        System.out.println("  Procesamiento local: "
                + SimulacionBully.PROCESAMIENTO_MS + " ms");
        System.out.println("  Timeout de elección: "
                + SimulacionBully.TIMEOUT_MS + " ms");
        System.out.println("  El tiempo de convergencia se mide desde el inicio de la");
        System.out.println("  elección hasta que el último proceso activo recibe COORDINATOR.");

        // Calentamiento de la JVM para que el tiempo real de la ejecución
        // detallada no incluya la compilación inicial de las clases.
        new SimulacionBully(5, 5, 2).ejecutar();

        SimulacionBully simulacion = new SimulacionBully(5, 5, 2);
        simulacion.imprimirEstado("1. ESTADO INICIAL (P5 es el coordinador)");

        ResultadoSimulacion resultado = simulacion.ejecutar();

        System.out.println();
        System.out.println("2. FALLA Y DETECCIÓN");
        System.out.println("  P5 fue desactivado. P2 no recibe respuesta y detecta la falla.");
        simulacion.getRegistro().imprimirDetalle();

        simulacion.imprimirEstado("3. ESTADO FINAL (después de la elección)");
        imprimirResumen(resultado);
        simulacion.getRegistro().imprimirResumen();

        ejecutarPruebas();
        imprimirAnalisis();
    }

    private static void imprimirResumen(ResultadoSimulacion resultado) {
        System.out.println();
        System.out.println("4. RESULTADOS DE LA ELECCIÓN");
        System.out.printf(Locale.US, "  Procesos: %d (activos después de la falla: %d)%n",
                resultado.getNumeroProcesos(), resultado.getProcesosActivos());
        System.out.printf("  Coordinador inicial: P%d (falló)%n",
                resultado.getCoordinadorInicial());
        System.out.printf("  Nuevo coordinador: P%d%n",
                resultado.getCoordinadorFinal());
        System.out.printf("  Mensajes ELECTION: %d%n", resultado.getMensajesElection());
        System.out.printf("  Mensajes OK: %d%n", resultado.getMensajesOk());
        System.out.printf("  Mensajes COORDINATOR: %d%n",
                resultado.getMensajesCoordinator());
        System.out.printf("  Mensajes totales: %d%n", resultado.getTotalMensajes());
        System.out.printf("  Tiempo hasta el anuncio COORDINATOR: %d ms (simulado)%n",
                resultado.getTiempoAnuncioMs());
        System.out.printf("  Tiempo de convergencia (último proceso notificado): %d ms (simulado)%n",
                resultado.getTiempoConvergenciaMs());
        System.out.printf(Locale.US,
                "  Tiempo real de ejecución (referencial): %.3f ms%n",
                resultado.getTiempoRealMs());
        System.out.println("  Elección correcta: "
                + (resultado.isEleccionCorrecta() ? "SÍ" : "NO"));
    }

    private static void ejecutarPruebas() {
        int[] tamanos = {3, 5, 7, 10, 20, 50};

        // Ejecución de calentamiento para que la JVM compile las clases antes
        // de medir el tiempo real de las pruebas.
        new SimulacionBully(5, 5, 2).ejecutar();

        System.out.println();
        System.out.println("5. PRUEBAS CON DIFERENTES CANTIDADES DE PROCESOS");
        System.out.println("   En todas las pruebas falla P(N), el coordinador inicial,");
        System.out.println("   y la elección la inicia P2.");
        System.out.println();
        System.out.printf(Locale.US,
                "%-4s %-8s %-7s %-10s %-6s %-12s %-8s %-11s %-15s %-11s %-9s%n",
                "N", "Activos", "Coord.", "ELECTION", "OK", "COORDINATOR",
                "Total", "T. anuncio", "T. convergencia", "T. real", "Correcta");
        System.out.println("-".repeat(112));

        boolean conteoTeoricoOk = true;

        for (int n : tamanos) {
            SimulacionBully simulacion = new SimulacionBully(n, n, 2);
            ResultadoSimulacion resultado = simulacion.ejecutar();

            int esperado = (n - 2) * (n - 1);
            if (resultado.getTotalMensajes() != esperado) {
                conteoTeoricoOk = false;
            }

            System.out.printf(Locale.US,
                    "%-4d %-8d P%-6d %-10d %-6d %-12d %-8d %-11s %-15s %-11s %-9s%n",
                    n,
                    resultado.getProcesosActivos(),
                    resultado.getCoordinadorFinal(),
                    resultado.getMensajesElection(),
                    resultado.getMensajesOk(),
                    resultado.getMensajesCoordinator(),
                    resultado.getTotalMensajes(),
                    resultado.getTiempoAnuncioMs() + " ms",
                    resultado.getTiempoConvergenciaMs() + " ms",
                    String.format(Locale.US, "%.3f ms", resultado.getTiempoRealMs()),
                    resultado.isEleccionCorrecta() ? "SÍ" : "NO");
        }

        System.out.println("-".repeat(112));
        System.out.println("Validación del conteo: M(N) = (N-2)(N-1) "
                + (conteoTeoricoOk ? "coincide en todas las pruebas." : "NO coincide."));
    }

    private static void imprimirAnalisis() {
        System.out.println();
        System.out.println("6. ANÁLISIS Y CONCLUSIONES");
        System.out.println("   - El nuevo coordinador es el proceso activo con el ID más alto:");
        System.out.println("     en el escenario de 5 procesos, P4. P5 estaba inactivo.");
        System.out.println("   - Mensajes del escenario: 6 ELECTION + 3 OK + 3 COORDINATOR = 12.");
        System.out.println("   - Para N procesos, con P(N) como coordinador que falla, el total");
        System.out.println("     de mensajes es M(N) = (N-2)(N-1), es decir, O(N^2).");
        System.out.println("   - El tiempo simulado de convergencia se mantiene en 54 ms para");
        System.out.println("     N >= 4 porque las elecciones de los procesos superiores se");
        System.out.println("     inician en paralelo y el factor dominante es el timeout del");
        System.out.println("     proceso activo de mayor ID. Para N = 3 es 42 ms porque P2");
        System.out.println("     espera directamente el timeout y se autoproclama.");
        System.out.println("   - El tiempo real de ejecución sí aumenta con N porque hay más");
        System.out.println("     mensajes y eventos que procesar, pero es un tiempo de CPU de la");
        System.out.println("     simulación, no el tiempo de red del algoritmo.");
        System.out.println("   - La principal ventaja es que el algoritmo es simple y garantiza");
        System.out.println("     que gane el proceso activo de mayor ID. La desventaja es el");
        System.out.println("     crecimiento cuadrático de mensajes cuando hay muchos nodos.");
    }
}
