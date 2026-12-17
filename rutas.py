import heapq

from db import obtener_tramos


def cargar_grafo():
    grafo = {}
    for t in obtener_tramos():
        grafo.setdefault(t["origen"], {})[t["destino"]] = t["minutos"]
        grafo.setdefault(t["destino"], {})[t["origen"]] = t["minutos"]   
    return grafo


def dijkstra(grafo, origen):
    
    dist = {nodo: float("inf") for nodo in grafo}
    previo = {origen: None}              
    dist[origen] = 0
    cola = [(0, origen)]                 
    cerrados = set()
    while cola:
        d, u = heapq.heappop(cola)       
        if u in cerrados:
            continue
        cerrados.add(u)
        for v, peso in grafo[u].items():
            if d + peso < dist[v]:       
                dist[v] = d + peso
                previo[v] = u
                heapq.heappush(cola, (dist[v], v))
    return dist, previo


def camino(previo, destino):
    ruta = []
    while destino is not None:
        ruta.append(destino)
        destino = previo[destino]
    return ruta[::-1]
