"""Análisis empírico: cuánto tardan los algoritmos y cuánto se equivoca el voraz.

Se ejecuta con: python medir_tiempos.py
Los milisegundos dependen del ordenador; lo importante es cómo crecen.
"""
import random
import time
from itertools import permutations

from asignacion import optimo, total_minutos, voraz

azar = random.Random(42)


def matriz(n):
    return [[azar.randint(1, 30) for _ in range(n)] for _ in range(n)]


def cronometrar(funcion, tiempos):
    inicio = time.perf_counter()
    resultado = funcion(tiempos)
    return resultado, (time.perf_counter() - inicio) * 1000


def fuerza_bruta(tiempos):
    n = len(tiempos)
    return min(sum(tiempos[perm[j]][j] for j in range(n)) for perm in permutations(range(n)))


print("1) Voraz O(n²) frente a húngaro O(n³)")
print(f"{'n':>5}{'voraz (ms)':>13}{'húngaro (ms)':>15}{'voraz: minutos de más':>24}")
for n in [10, 50, 100, 200, 400]:
    t = matriz(n)
    a_voraz, ms_voraz = cronometrar(voraz, t)
    a_hung, ms_hung = cronometrar(optimo, t)
    exceso = 100 * (total_minutos(a_voraz, t) / total_minutos(a_hung, t) - 1)
    print(f"{n:>5}{ms_voraz:>13.2f}{ms_hung:>15.2f}{exceso:>23.0f}%")

print("\n2) Fuerza bruta O(n!): probar todos los repartos posibles")
print(f"{'n':>5}{'repartos':>12}{'tiempo (ms)':>14}")
for n in range(4, 10):
    t = matriz(n)
    _, ms = cronometrar(fuerza_bruta, t)
    repartos = 1
    for k in range(2, n + 1):
        repartos *= k
    print(f"{n:>5}{repartos:>12}{ms:>14.1f}")
