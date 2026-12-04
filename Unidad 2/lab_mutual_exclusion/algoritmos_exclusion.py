"""APE 009: exclusión mutua distribuida con procesos y paso de mensajes.

Python 3.8 o superior; solo bibliotecas estándar. Ejecutar desde una terminal:
    python algoritmos_exclusion.py
    python algoritmos_exclusion.py --algoritmo todos --rapido

Supuestos: procesos operativos, entrega fiable y un único token inicial.
No implementa recuperación de caídas, particiones ni pérdida del token.
Los mensajes de control del laboratorio no se cuentan como tráfico del algoritmo.
"""

import argparse
from collections import deque
import multiprocessing as mp
from queue import Empty
import random
import threading
import time


# Cambia estos valores para experimentar, sin instalar dependencias.
NUM_NODOS = 3
ACCESOS_POR_NODO = 2
ESPERA_NORMAL = (1.0, 4.0)
DURACION_SC = (0.5, 1.5)
ESPERA_ANILLO = (0.5, 1.5)
VUELTAS_EXPERIMENTO = 6


def registrar(datos, texto):
    with datos["impresion"]:
        transcurrido = time.monotonic() - datos["inicio"]
        print("[{:.3f} s] {}".format(transcurrido, texto), flush=True)


def enviar(cola, mensaje, datos):
    # Solo contar REQUEST, GRANT, RELEASE, REPLY y TOKEN.
    with datos["mensajes"].get_lock():
        datos["mensajes"].value += 1
    cola.put(mensaje)


def entrar_sc(nodo, nombre, datos):
    # Instrumentación: este candado SOLO protege los contadores.
    # No permanece adquirido durante la SC ni coordina el algoritmo.
    with datos["monitor"]:
        datos["activos"].value += 1
        datos["max_activos"].value = max(
            datos["max_activos"].value, datos["activos"].value
        )
        if datos["activos"].value != 1:
            raise RuntimeError("VIOLACIÓN: dos nodos dentro de la SC")
        datos["accesos"][nodo] += 1
    registrar(datos, "[{}] Nodo {} ENTRANDO a la SC".format(nombre, nodo))


def salir_sc(nodo, nombre, datos):
    registrar(datos, "[{}] Nodo {} SALIENDO de la SC".format(nombre, nodo))
    with datos["monitor"]:
        datos["activos"].value -= 1


def ejecutar_sc(nodo, nombre, datos, rng):
    entrar_sc(nodo, nombre, datos)
    time.sleep(rng.uniform(*datos["duracion_sc"]))
    salir_sc(nodo, nombre, datos)


# 1. SERVIDOR CENTRALIZADO -----------------------------------------------
def servidor_centralizado(entrada, permisos, datos):
    pendientes = deque()
    propietario = None
    while True:
        tipo, nodo = entrada.get()  # Espera bloqueante, sin Queue.empty().
        if tipo == "STOP":
            return
        if tipo == "REQUEST":
            pendientes.append(nodo)
            registrar(datos, "[Centralizado] Servidor recibe REQUEST de {}".format(nodo))
        elif tipo == "RELEASE":
            if propietario != nodo:
                raise RuntimeError("RELEASE de un nodo que no posee la SC")
            propietario = None
            registrar(datos, "[Centralizado] Servidor recibe RELEASE de {}".format(nodo))

        if propietario is None and pendientes:
            propietario = pendientes.popleft()
            registrar(datos, "[Centralizado] Servidor envía GRANT a {}".format(propietario))
            enviar(permisos[propietario], "GRANT", datos)


def nodo_centralizado(nodo, entrada, permiso, finalizados, datos):
    rng = random.Random(datos["semilla"] + nodo)
    datos["arranque"].wait()
    for _ in range(datos["repeticiones"]):
        time.sleep(rng.uniform(*datos["espera"]))
        registrar(datos, "[Centralizado] Nodo {} envía REQUEST".format(nodo))
        enviar(entrada, ("REQUEST", nodo), datos)
        if permiso.get() != "GRANT":
            raise RuntimeError("Permiso inesperado")
        ejecutar_sc(nodo, "Centralizado", datos, rng)
        enviar(entrada, ("RELEASE", nodo), datos)
    finalizados.put(nodo)


# 2. RICART Y AGRAWALA ---------------------------------------------------
def nodo_ricart(nodo, colas, finalizados, datos):
    rng = random.Random(datos["semilla"] + nodo)
    condicion = threading.Condition()
    reloj = 0
    estado = "RELEASED"
    mi_solicitud = None
    numero_solicitud = 0
    respuestas = set()
    diferidas = {}  # nodo -> número de su solicitud pendiente.

    def responder(destino, numero):
        # Se llama con la condición adquirida: protege reloj y estado.
        nonlocal reloj
        reloj += 1
        registrar(datos, "[R&A] {} -> {} REPLY solicitud={} reloj={}".format(
            nodo, destino, numero, reloj))
        enviar(colas[destino], ("REPLY", nodo, numero, None, reloj), datos)

    def recibir():
        nonlocal reloj
        while True:
            mensaje = colas[nodo].get()
            if mensaje == "STOP":
                return
            tipo, origen, numero, marca_solicitud, marca_envio = mensaje
            with condicion:
                reloj = max(reloj, marca_envio) + 1
                if tipo == "REQUEST":
                    prioridad_ajena = (marca_solicitud, origen)
                    aplazar = estado == "HELD" or (
                        estado == "WANTED" and mi_solicitud < prioridad_ajena
                    )
                    if aplazar:
                        diferidas[origen] = numero
                        registrar(datos, "[R&A] Nodo {} DIFIERE respuesta a {} ({})".format(
                            nodo, origen, estado))
                    else:
                        responder(origen, numero)
                elif tipo == "REPLY" and estado == "WANTED" and numero == numero_solicitud:
                    respuestas.add(origen)
                    condicion.notify_all()

    # El receptor sigue atendiendo mensajes mientras el proceso espera,
    # ejecuta la SC o ya terminó sus propias solicitudes.
    receptor = threading.Thread(target=recibir, daemon=True)
    receptor.start()
    datos["arranque"].wait()

    for _ in range(datos["repeticiones"]):
        time.sleep(rng.uniform(*datos["espera"]))
        with condicion:
            estado = "WANTED"
            numero_solicitud += 1
            reloj += 1
            mi_solicitud = (reloj, nodo)
            respuestas.clear()
            registrar(datos, "[R&A] Nodo {} WANTED prioridad={}".format(nodo, mi_solicitud))
            for destino in range(datos["nodos"]):
                if destino != nodo:
                    reloj += 1
                    registrar(datos, "[R&A] {} -> {} REQUEST marca={} reloj={}".format(
                        nodo, destino, mi_solicitud[0], reloj))
                    enviar(colas[destino], (
                        "REQUEST", nodo, numero_solicitud, mi_solicitud[0], reloj
                    ), datos)
            condicion.wait_for(lambda: len(respuestas) == datos["nodos"] - 1)
            estado = "HELD"

        ejecutar_sc(nodo, "R&A", datos, rng)

        with condicion:
            estado = "RELEASED"
            for destino, numero in diferidas.items():
                responder(destino, numero)
            diferidas.clear()
            mi_solicitud = None

    finalizados.put(nodo)
    # El padre envía STOP solamente cuando TODOS terminaron sus accesos.
    receptor.join()


# 3. ANILLO DE TOKEN Y EXPERIMENTO ---------------------------------------
def nodo_anillo(nodo, colas, finalizados, datos):
    rng = random.Random(datos["semilla"] + nodo)
    tiene_token = nodo == 0  # Único token inicial; no es un mensaje de red.
    datos["arranque"].wait()

    for vuelta in range(datos["repeticiones"]):
        if not tiene_token:
            if colas[nodo].get() != "TOKEN":
                raise RuntimeError("Mensaje inesperado en el anillo")
            tiene_token = True
        registrar(datos, "[Anillo] Nodo {} RECIBE TOKEN, vuelta {}".format(nodo, vuelta + 1))

        # En el experimento todos quieren entrar en cada turno: así se
        # observa si el nodo 0 impide el acceso de los otros participantes.
        quiere_sc = datos["experimento"] or rng.choice([True, True, False])
        if quiere_sc:
            ejecutar_sc(nodo, "Anillo", datos, rng)
        else:
            registrar(datos, "[Anillo] Nodo {} no requiere la SC".format(nodo))

        siguiente = (nodo + 1) % datos["nodos"]
        tiene_token = False
        registrar(datos, "[Anillo] {} -> {} TOKEN".format(nodo, siguiente))
        enviar(colas[siguiente], "TOKEN", datos)

        # El nodo 0 solicita continuamente: elimina su espera fuera de SC.
        espera = 0.0 if datos["experimento"] and nodo == 0 else rng.uniform(*datos["espera_anillo"])
        time.sleep(espera)
    finalizados.put(nodo)


# LANZAMIENTO, SUPERVISIÓN Y RESULTADOS ----------------------------------
def esperar_finalizacion(procesos, finalizados, total, limite):
    terminados = set()
    vencimiento = time.monotonic() + limite
    while len(terminados) < total:
        if time.monotonic() > vencimiento:
            raise TimeoutError("Se excedió el tiempo de la prueba; posible bloqueo")
        for proceso in procesos:
            if proceso.exitcode not in (None, 0):
                raise RuntimeError("Falló el proceso {}".format(proceso.name))
        try:
            terminados.add(finalizados.get(timeout=0.1))
        except Empty:
            pass


def ejecutar(algoritmo, args):
    # spawn funciona tanto en Windows como en Linux/WSL.
    ctx = mp.get_context("spawn")
    experimento = algoritmo == "experimento"
    repeticiones = args.repeticiones
    if repeticiones is None:
        repeticiones = VUELTAS_EXPERIMENTO if experimento else ACCESOS_POR_NODO
    datos = {
        "nodos": args.nodos, "repeticiones": repeticiones,
        "semilla": args.semilla, "experimento": experimento,
        "inicio": time.monotonic(), "impresion": ctx.Lock(),
        "monitor": ctx.Lock(), "arranque": ctx.Event(),
        "activos": ctx.Value("i", 0), "max_activos": ctx.Value("i", 0),
        "accesos": ctx.Array("i", args.nodos), "mensajes": ctx.Value("i", 0),
        "espera": (0.0, 0.03) if args.rapido else ESPERA_NORMAL,
        "duracion_sc": (0.01, 0.03) if args.rapido else DURACION_SC,
        "espera_anillo": (0.01, 0.03) if args.rapido else ESPERA_ANILLO,
    }
    finalizados = ctx.Queue()
    colas = [ctx.Queue() for _ in range(args.nodos)]
    entrada = ctx.Queue() if algoritmo == "centralizado" else None
    servidor = None
    procesos = []
    print("\n=== {} | {} nodos | {} repeticiones ===".format(
        algoritmo.upper(), args.nodos, repeticiones), flush=True)
    if experimento:
        print("Experimento: nodo 0 sin espera externa; todos solicitan en cada turno.", flush=True)
    try:
        if algoritmo == "centralizado":
            servidor = ctx.Process(target=servidor_centralizado, args=(entrada, colas, datos), name="coordinador")
            servidor.start()
        for nodo in range(args.nodos):
            if algoritmo == "centralizado":
                objetivo = nodo_centralizado
                parametros = (nodo, entrada, colas[nodo], finalizados, datos)
            else:
                objetivo = nodo_ricart if algoritmo == "ricart" else nodo_anillo
                parametros = (nodo, colas, finalizados, datos)
            proceso = ctx.Process(target=objetivo, args=parametros, name="nodo-{}".format(nodo))
            proceso.start()
            procesos.append(proceso)
        datos["arranque"].set()
        supervisados = procesos + ([servidor] if servidor else [])
        esperar_finalizacion(supervisados, finalizados, args.nodos, args.limite)

        if algoritmo == "ricart":
            for cola in colas:
                cola.put("STOP")
        # Esperar el cierre de los emisores garantiza que su último RELEASE
        # salió de las colas antes de ordenar el cierre del coordinador.
        for proceso in procesos:
            proceso.join(timeout=5)
            if proceso.is_alive() or proceso.exitcode != 0:
                raise RuntimeError("El proceso {} no cerró correctamente".format(proceso.name))
        if servidor:
            entrada.put(("STOP", None))
            servidor.join(timeout=5)
            if servidor.is_alive() or servidor.exitcode != 0:
                raise RuntimeError("El coordinador no cerró correctamente")

        accesos = list(datos["accesos"])
        total_mensajes = datos["mensajes"].value
        if datos["activos"].value != 0 or datos["max_activos"].value > 1:
            raise RuntimeError("La verificación de exclusión mutua falló")
        if algoritmo in ("centralizado", "ricart") or experimento:
            if accesos != [repeticiones] * args.nodos:
                raise RuntimeError("Faltan accesos esperados")
        if algoritmo == "centralizado":
            esperados = 3 * args.nodos * repeticiones
        elif algoritmo == "ricart":
            esperados = 2 * (args.nodos - 1) * args.nodos * repeticiones
        else:
            esperados = args.nodos * repeticiones
        if total_mensajes != esperados:
            raise RuntimeError("Conteo de mensajes inesperado")
        print("\nRESULTADO: ejecución completa; sin superposición de secciones críticas.")
        for nodo, cantidad in enumerate(accesos):
            print("Nodo {}: {} accesos".format(nodo, cantidad))
        print("Mensajes del algoritmo: {}".format(total_mensajes))
        print("Máximo de nodos simultáneamente en SC: {}".format(datos["max_activos"].value))
        if algoritmo == "anillo":
            print("Las repeticiones son turnos de token; un nodo puede decidir no entrar.")
        if algoritmo in ("anillo", "experimento"):
            print("El conteo incluye el último pase del token al nodo 0, al cerrar la simulación.")
        if experimento:
            print("No se observó inanición en esta prueba: todos accedieron en cada vuelta.")
            print("Reducir la espera del nodo 0 conserva el turno de los demás si entrega el token.")
        return accesos, total_mensajes
    finally:
        for proceso in procesos + ([servidor] if servidor else []):
            if proceso.is_alive():
                proceso.terminate()
            proceso.join(timeout=2)
        for cola in colas + [finalizados] + ([entrada] if entrada is not None else []):
            cola.close()
            cola.join_thread()


def entero_positivo(texto):
    valor = int(texto)
    if valor < 1:
        raise argparse.ArgumentTypeError("El valor debe ser mayor que cero")
    return valor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--algoritmo", choices=["centralizado", "ricart", "anillo", "experimento", "todos"])
    parser.add_argument("--nodos", type=entero_positivo, default=NUM_NODOS)
    parser.add_argument("--repeticiones", type=entero_positivo)
    parser.add_argument("--semilla", type=int, default=9)
    parser.add_argument("--limite", type=entero_positivo, default=120, help="Tiempo máximo por ejecución en segundos")
    parser.add_argument("--rapido", action="store_true", help="Reduce las esperas para verificar el programa")
    args = parser.parse_args()
    if args.algoritmo is None:
        print("--- Práctica de Exclusión Mutua Distribuida ---")
        print("1. Servidor Centralizado\n2. Ricart y Agrawala\n3. Anillo de Token\n4. Experimento de inanición\n5. Ejecutar todos")
        opcion = input("Seleccione una opción (1-5): ").strip()
        args.algoritmo = {"1": "centralizado", "2": "ricart", "3": "anillo", "4": "experimento", "5": "todos"}.get(opcion)
        if args.algoritmo is None:
            parser.error("Opción no válida")
    algoritmos = ["centralizado", "ricart", "anillo", "experimento"] if args.algoritmo == "todos" else [args.algoritmo]
    for algoritmo in algoritmos:
        ejecutar(algoritmo, args)


if __name__ == "__main__":
    mp.freeze_support()
    main()
