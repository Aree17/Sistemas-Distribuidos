"""Cliente de la APE 2: envía mensajes y espera la respuesta en archivos.

Solo conoce los archivos del canal y el formato de línea:  identificador|texto
"""

import time
import uuid
from pathlib import Path

CANAL = Path(__file__).resolve().parents[1] / "canal"
ENTRADA = CANAL / "entrada_servidor.txt"
SALIDA = CANAL / "salida_servidor.txt"
LATENCIA = 2.0  # segundos entre consultas de la respuesta
ESPERA_MAXIMA = 10.0


def enviar(texto):
    identificador = uuid.uuid4().hex[:8]
    CANAL.mkdir(exist_ok=True)
    with ENTRADA.open("a", encoding="utf-8", newline="\n") as archivo:
        archivo.write(f"{identificador}|{texto}\n")
    return identificador


def buscar_respuesta(identificador):
    if not SALIDA.exists():
        return None
    for linea in SALIDA.read_text(encoding="utf-8").splitlines(keepends=True):
        recibido, _, texto = linea.partition("|")
        if recibido == identificador and texto.endswith("\n"):
            return texto.rstrip("\n")
    return None


def esperar_respuesta(identificador):
    limite = time.monotonic() + ESPERA_MAXIMA
    while time.monotonic() < limite:
        time.sleep(LATENCIA)
        respuesta = buscar_respuesta(identificador)
        if respuesta is not None:
            return respuesta
    return None


def main():
    print("Cliente listo. Escribe 'salir' para terminar.")
    while True:
        try:
            texto = input("Mensaje: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if texto.lower() == "salir":
            break
        if not texto:
            print("El mensaje está vacío; no se envió.")
            continue
        identificador = enviar(texto)
        print(f"Enviado con id {identificador}. Esperando respuesta...")
        respuesta = esperar_respuesta(identificador)
        if respuesta is None:
            print("Sin respuesta: comprueba que el servidor esté en ejecución.")
        else:
            print(f"Respuesta: {respuesta}")


if __name__ == "__main__":
    main()
