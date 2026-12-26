"""Servidor de la APE 2: atiende mensajes que llegan por un archivo de texto.

Formato de cada línea del canal:  identificador|texto
"""

import time
from pathlib import Path

CANAL = Path(__file__).resolve().parents[1] / "canal"
ENTRADA = CANAL / "entrada_servidor.txt"
SALIDA = CANAL / "salida_servidor.txt"
INTERVALO = 1.0  # segundos entre revisiones


def leer_mensajes(ruta):
    """Devuelve los pares (identificador, texto) de las líneas completas."""
    contenido = ruta.read_text(encoding="utf-8")
    mensajes = []
    for linea in contenido.splitlines(keepends=True):
        if not linea.endswith("\n"):
            break  # línea a medio escribir: se leerá en la próxima revisión
        identificador, separador, texto = linea.rstrip("\n").partition("|")
        if separador and identificador and texto.strip():
            mensajes.append((identificador, texto))
    return mensajes


def procesar(texto):
    return texto.upper()


def atender_pendientes(atendidos):
    """Procesa los mensajes nuevos y devuelve cuántos atendió."""
    nuevos = 0
    for identificador, texto in leer_mensajes(ENTRADA):
        if identificador in atendidos:
            continue
        resultado = procesar(texto)
        with SALIDA.open("a", encoding="utf-8", newline="\n") as archivo:
            archivo.write(f"{identificador}|{resultado}\n")
        atendidos.add(identificador)
        nuevos += 1
        print(f"[{identificador}] {texto} -> {resultado}", flush=True)
    return nuevos


def main():
    CANAL.mkdir(exist_ok=True)
    ENTRADA.touch()
    SALIDA.touch()
    # Lo que ya tiene respuesta no se repite, aunque el servidor se reinicie.
    atendidos = {identificador for identificador, _ in leer_mensajes(SALIDA)}

    print(f"Servidor activo. Revisando {ENTRADA.name} cada {INTERVALO:g} s", flush=True)
    print("Presiona Ctrl+C para detenerlo.", flush=True)
    try:
        while True:
            atender_pendientes(atendidos)
            time.sleep(INTERVALO)
    except KeyboardInterrupt:
        print("\nServidor detenido.")


if __name__ == "__main__":
    main()
