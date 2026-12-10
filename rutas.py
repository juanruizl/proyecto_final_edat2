"""Rutas: el mapa como grafo y el camino más corto con Dijkstra."""
import heapq

from db import obtener_tramos


def cargar_grafo():
    """{barrio: {vecino: minutos}} a partir de la tabla tramo (lista de adyacencia)."""
    grafo = {}
    for t in obtener_tramos():
        grafo.setdefault(t["origen"], {})[t["destino"]] = t["minutos"]
        grafo.setdefault(t["destino"], {})[t["origen"]] = t["minutos"]   # ida y vuelta
    return grafo


def dijkstra(grafo, origen):
    """Minutos desde origen a todos los barrios y de dónde se viene a cada uno.

    Coste: O((V + E) log V) con la cola de prioridad (heapq).
    """
    dist = {nodo: float("inf") for nodo in grafo}
    previo = {origen: None}              # de dónde vengo: para reconstruir la ruta
    dist[origen] = 0
    cola = [(0, origen)]                 # (distancia, nodo)
    cerrados = set()
    while cola:
        d, u = heapq.heappop(cola)       # el pivote: el más cercano sin cerrar
        if u in cerrados:
            continue
        cerrados.add(u)
        for v, peso in grafo[u].items():
            if d + peso < dist[v]:       # relajar la arista u -> v
                dist[v] = d + peso
                previo[v] = u
                heapq.heappush(cola, (dist[v], v))
    return dist, previo


def camino(previo, destino):
    """Reconstruye la ruta yendo hacia atrás desde el destino."""
    ruta = []
    while destino is not None:
        ruta.append(destino)
        destino = previo[destino]
    return ruta[::-1]
