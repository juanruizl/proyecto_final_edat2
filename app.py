"""RescueOpt: el menú. Lo único que habla con el usuario.

app.py no sabe SQL ni Dijkstra: llama a db.py, rutas.py y asignacion.py.
"""
import db
from asignacion import matriz_tiempos, optimo, total_minutos, voraz
from rutas import cargar_grafo, camino, dijkstra


def ver_camiones():
    print(f"\n{'Id':<4}{'Camión':<12}{'Parque en':<14}Estado")
    for c in db.obtener_camiones():
        estado = "libre" if c["disponible"] else "en una emergencia"
        print(f"{c['id']:<4}{c['nombre']:<12}{c['barrio']:<14}{estado}")


def ver_emergencias():
    print(f"\n{'Id':<4}{'Tipo':<26}{'Barrio':<14}Atendida por")
    for e in db.obtener_emergencias():
        atendida = f"{e['camion']} ({e['minutos']} min)" if e["camion"] else "PENDIENTE"
        print(f"{e['id']:<4}{e['tipo']:<26}{e['barrio']:<14}{atendida}")


def pedir_barrio(grafo, texto):
    """Pide un barrio hasta que exista en el mapa."""
    while True:
        barrio = input(texto).strip()
        if barrio in grafo:
            return barrio
        print("Ese barrio no está en el mapa. Barrios:", ", ".join(sorted(grafo)))


def nueva_emergencia(grafo):
    tipo = input("Tipo de emergencia: ").strip() or "Sin especificar"
    barrio = pedir_barrio(grafo, "Barrio: ")
    db.crear_emergencia(tipo, barrio)
    print("Emergencia registrada.")


def ruta(grafo):
    origen = pedir_barrio(grafo, "Desde: ")
    destino = pedir_barrio(grafo, "Hasta: ")
    dist, previo = dijkstra(grafo, origen)
    print(f"Ruta: {' -> '.join(camino(previo, destino))} ({dist[destino]} min)")


def mostrar(nombre, asignacion, tiempos, camiones, emergencias):
    print(f"\n{nombre}")
    for j, e in enumerate(emergencias):
        lugar = f"{e['tipo']} en {e['barrio']}"
        if j in asignacion:
            i = asignacion[j]
            print(f"  {lugar:<38} <- {camiones[i]['nombre']} "
                  f"desde {camiones[i]['barrio']} ({tiempos[i][j]} min)")
        else:
            print(f"  {lugar:<38} <- espera, no quedan camiones")
    print(f"  Total: {total_minutos(asignacion, tiempos)} minutos")


def asignar(grafo):
    camiones = db.obtener_camiones(solo_libres=True)
    emergencias = db.obtener_emergencias(solo_pendientes=True)
    if not camiones or not emergencias:
        print("Hace falta al menos un camión libre y una emergencia pendiente.")
        return

    tiempos = matriz_tiempos(grafo, camiones, emergencias)

    print("\nMinutos de cada camión a cada emergencia:")
    print(" " * 12 + "".join(f"E{e['id']:<5}" for e in emergencias))
    for i, c in enumerate(camiones):
        print(f"{c['nombre']:<12}" + "".join(f"{t:<6}" for t in tiempos[i]))

    resultado_voraz = voraz(tiempos)
    resultado_hungaro = optimo(tiempos)
    mostrar("VORAZ (cada emergencia, el camión libre más cercano)",
            resultado_voraz, tiempos, camiones, emergencias)
    mostrar("HÚNGARO (el mínimo total de minutos)",
            resultado_hungaro, tiempos, camiones, emergencias)

    eleccion = input("\n¿Guardar cuál? (v = voraz, h = húngaro, otra tecla = ninguna): ").lower()
    elegido = {"v": resultado_voraz, "h": resultado_hungaro}.get(eleccion)
    if elegido is None:
        print("No se guarda nada.")
        return
    db.guardar_asignacion([(emergencias[j]["id"], camiones[i]["id"], tiempos[i][j])
                           for j, i in elegido.items()])
    print("Asignación guardada: esos camiones ya no están libres.")


def reiniciar():
    db.init_db(reiniciar=True)
    print("Datos de ejemplo restaurados.")


def main():
    db.init_db()
    grafo = cargar_grafo()
    opciones = {
        "1": ("Ver camiones", ver_camiones),
        "2": ("Ver emergencias", ver_emergencias),
        "3": ("Registrar una emergencia", lambda: nueva_emergencia(grafo)),
        "4": ("Ruta más corta entre dos barrios", lambda: ruta(grafo)),
        "5": ("Asignar camiones (voraz contra húngaro)", lambda: asignar(grafo)),
        "6": ("Reiniciar los datos de ejemplo", reiniciar),
    }
    print("=== RescueOpt: camiones de bomberos ===")
    while True:
        print()
        for k, (texto, _) in opciones.items():
            print(k, texto)
        eleccion = input("Opción (q para salir): ").strip()
        if eleccion == "q":
            break
        opciones.get(eleccion, ("", lambda: print("No existe")))[1]()


if __name__ == "__main__":
    main()
