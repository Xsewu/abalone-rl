"""Wyznacza numerycznie T_max i L_max: największą liczbę trójkątów i szeregów 3 kul
dla 14 kul jednego gracza na planszy (raport, sekcja 3.4).

Przeszukiwanie: symulowane wyżarzanie po układach 14 pól z wieloma restartami.
Wynik jest dolnym oszacowaniem maksimum. Dla trójkątów zgadza się z wartością
teoretyczną: maksymalna liczba krawędzi n punktów siatki trójkątnej to
floor(3n - sqrt(12n - 3)) (Harary, Harborth), a ze wzoru Eulera trójkątów jest
e - n + 1, czyli floor(2n + 1 - sqrt(12n - 3)) = 16 dla n = 14.
Wynik z 2026-11-30: T_max = 16, L_max = 16.

Uruchomienie: .venv/Scripts/python.exe experiments/formation_maxima.py
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from abalone_rl.engine.board import PLAYABLE  # noqa: E402
from abalone_rl.features import LINES, TRIANGLES  # noqa: E402

N_MARBLES = 14


def build_index(patterns):
    by_cell = {i: [] for i in PLAYABLE}
    for p in patterns:
        for i in p:
            by_cell[i].append(p)
    return by_cell


def score(cells, patterns):
    return sum(1 for p in patterns if all(i in cells for i in p))


def anneal(patterns, rng, steps=20000, t0=2.0):
    by_cell = build_index(patterns)
    cells = set(rng.sample(PLAYABLE, N_MARBLES))
    current = score(cells, patterns)
    best = current
    for step in range(steps):
        temp = t0 * (1 - step / steps) + 1e-3
        out = rng.choice(tuple(cells))
        into = rng.choice([i for i in PLAYABLE if i not in cells])
        delta = -sum(1 for p in by_cell[out] if all(i in cells for i in p))
        cells.remove(out)
        cells.add(into)
        delta += sum(1 for p in by_cell[into] if all(i in cells for i in p))
        if delta >= 0 or rng.random() < math.exp(delta / temp):
            current += delta
            best = max(best, current)
        else:
            cells.remove(into)
            cells.add(out)
    return best


def main(restarts=40, seed=0):
    rng = random.Random(seed)
    for name, patterns in (("T_max (trójkąty)", TRIANGLES), ("L_max (szeregi 3 kul)", LINES)):
        results = [anneal(patterns, rng) for _ in range(restarts)]
        print(f"{name}: {max(results)}  (najczęstszy wynik restartu: {max(set(results), key=results.count)})")


if __name__ == "__main__":
    main()
