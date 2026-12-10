"""Asignación: qué camión va a cada emergencia.

Las dos funciones reciben la misma matriz tiempos[i][j] (minutos del camión i a
la emergencia j) y devuelven un diccionario {emergencia: camión}.
"""
from rutas import dijkstra


def matriz_tiempos(grafo, camiones, emergencias):
    """tiempos[i][j] = minutos que tarda el camión i en llegar a la emergencia j.

    Basta un Dijkstra por emergencia: las calles son de doble sentido, así que
    la distancia de la emergencia al camión es la misma que la del camión a ella.
    """
    tiempos = [[0] * len(emergencias) for _ in camiones]
    for j, e in enumerate(emergencias):
        dist, _ = dijkstra(grafo, e["barrio"])
        for i, c in enumerate(camiones):
            tiempos[i][j] = dist[c["barrio"]]
    return tiempos


def voraz(tiempos):
    """Las emergencias se atienden por orden de llegada y cada una se lleva
    el camión libre más cercano. Rápido, pero no siempre óptimo.

    Coste: O(n·m), n camiones y m emergencias.
    """
    libres = set(range(len(tiempos)))
    asignacion = {}
    columnas = len(tiempos[0]) if tiempos else 0
    for j in range(columnas):
        if not libres:                   # no quedan camiones: el resto espera
            break
        mejor = min(libres, key=lambda i: (tiempos[i][j], i))   # en empate, el primero
        asignacion[j] = mejor
        libres.remove(mejor)
    return asignacion


def hungaro(costes):
    """Algoritmo húngaro (Kuhn-Munkres), la versión O(n³) vista en clase (S18).

    Recibe una matriz cuadrada y devuelve {columna: fila} con el coste total mínimo.
    """
    n, INF = len(costes), float("inf")
    u, v, fila_de = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)   # u, v: lo restado a filas y columnas
    for i in range(1, n + 1):            # se mete una fila cada vez
        fila_de[0], j0 = i, 0
        minv, previa, usada = [INF] * (n + 1), [0] * (n + 1), [False] * (n + 1)
        while True:                      # Dijkstra sobre costes reducidos
            usada[j0] = True
            i0, delta, j1 = fila_de[j0], INF, 0
            for j in range(1, n + 1):
                if not usada[j]:
                    reducido = costes[i0 - 1][j - 1] - u[i0] - v[j]
                    if reducido < minv[j]:
                        minv[j], previa[j] = reducido, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(n + 1):       # el paso 4: restar delta, sumarlo en los cruces
                if usada[j]:
                    u[fila_de[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if fila_de[j0] == 0:         # columna libre: hay camino
                break
        while j0:                        # camino de aumento: reasignar hacia atrás
            j1 = previa[j0]
            fila_de[j0] = fila_de[j1]
            j0 = j1
    return {j - 1: fila_de[j] - 1 for j in range(1, n + 1)}


def optimo(tiempos):
    """Asignación óptima con el húngaro, aunque haya distinto número de camiones y emergencias.

    El húngaro necesita una matriz cuadrada: se rellena con camiones o emergencias
    ficticios de coste 0. La emergencia que se lleva un camión ficticio espera.
    """
    n = len(tiempos)
    m = len(tiempos[0]) if n else 0
    if n == 0 or m == 0:
        return {}
    lado = max(n, m)
    cuadrada = [[tiempos[i][j] if i < n and j < m else 0 for j in range(lado)]
                for i in range(lado)]
    reparto = hungaro(cuadrada)
    return {j: i for j, i in reparto.items() if j < m and i < n}   # fuera los ficticios


def total_minutos(asignacion, tiempos):
    return sum(tiempos[i][j] for j, i in asignacion.items())
