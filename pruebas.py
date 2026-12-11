"""Pruebas sencillas con assert. Se ejecutan con: python pruebas.py"""
import random
from itertools import permutations

from asignacion import optimo, total_minutos, voraz
from rutas import camino, dijkstra

# 1) Dijkstra en un grafo pequeño hecho a mano
grafo = {
    "A": {"B": 4, "C": 1},
    "B": {"A": 4, "C": 2, "D": 5},
    "C": {"A": 1, "B": 2, "D": 8},
    "D": {"B": 5, "C": 8},
}
dist, previo = dijkstra(grafo, "A")
assert dist == {"A": 0, "B": 3, "C": 1, "D": 8}
assert camino(previo, "D") == ["A", "C", "B", "D"]       # A-C-B-D = 1+2+5 = 8, mejor que A-C-D = 9

# 2) Ejemplo 3x3 de clase (S18): el óptimo cuesta 10
t3 = [[14, 5, 8], [2, 12, 6], [7, 8, 3]]
assert total_minutos(optimo(t3), t3) == 10

# 3) Ejemplo 4x4 de clase (S18): el voraz da 20 y el óptimo 11
#    Filas = riders (Ana, Bruno, Carla, David), columnas = pedidos (P1..P4)
t4 = [[1, 7, 3, 4], [1, 8, 9, 7], [9, 4, 1, 8], [9, 5, 9, 6]]
assert total_minutos(voraz(t4), t4) == 20
assert optimo(t4) == {0: 1, 1: 3, 2: 2, 3: 0}            # P1-Bruno, P2-David, P3-Carla, P4-Ana
assert total_minutos(optimo(t4), t4) == 11

# 4) Más emergencias que camiones: solo se atienden tantas como camiones haya
t_rect = [[3, 9, 4], [8, 2, 7]]                           # 2 camiones, 3 emergencias
assert len(voraz(t_rect)) == 2 and len(optimo(t_rect)) == 2
assert total_minutos(optimo(t_rect), t_rect) == 5         # 3 + 2


# 5) El húngaro coincide con probar todas las permutaciones (fuerza bruta)
def fuerza_bruta(tiempos):
    n = len(tiempos)
    return min(sum(tiempos[perm[j]][j] for j in range(n)) for perm in permutations(range(n)))


azar = random.Random(1)
for _ in range(200):
    n = azar.randint(1, 6)
    t = [[azar.randint(1, 30) for _ in range(n)] for _ in range(n)]
    assert total_minutos(optimo(t), t) == fuerza_bruta(t)
    assert total_minutos(voraz(t), t) >= fuerza_bruta(t)   # el voraz nunca mejora el óptimo

print("Todas las pruebas pasan.")
