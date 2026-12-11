public class PracticaBully {
    public static void main(String[] args) {
        Proceso[] procesos = {
            new Proceso(1, true),
            new Proceso(2, true),
            new Proceso(3, false)
        };

        System.out.println("REPRESENTACION DE PROCESOS DISTRIBUIDOS");

        for (Proceso proceso : procesos) {
            proceso.mostrarEstado();
        }
    }
}