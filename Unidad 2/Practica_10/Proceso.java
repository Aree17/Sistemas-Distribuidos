public class Proceso {
    private final int id;
    private boolean activo;

    public Proceso(int id, boolean activo) {
        this.id = id;
        this.activo = activo;
    }

    public void mostrarEstado() {
        System.out.println(
            "Proceso P" + id + " | Estado: "
            + (activo ? "ACTIVO" : "INACTIVO")
        );
    }
}