"""Wyniki agentów bazowych między sobą, według protokołu oceny z raportu.

Połowa partii każdym kolorem, 4 losowe półruchy otwierające, punkty ± 95% CI,
odsetki W/R/P, bilans kul i średnia długość partii. Sam silnik, bez torcha.
    .venv/Scripts/python.exe experiments/baselines_eval.py alphabeta2 random --games 500 --workers 8
"""
import argparse
import math
import random
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from abalone_rl.engine import BLACK, WHITE, GameState
from abalone_rl.env.abalone_env import make_opponent


def play(spec_a: str, spec_b: str, color_a: int, opening_plies: int, seed: int):
    """Jedna partia agenta A (kolor ``color_a``) z agentem B; zwraca (punkty A, bilans kul A, półruchy)."""
    agents = {color_a: make_opponent(spec_a, seed), -color_a: make_opponent(spec_b, seed + 1)}
    rng = random.Random(seed)
    state = GameState()
    for _ in range(opening_plies):
        state = state.play(rng.choice(state.legal_moves()))
    while not state.is_terminal:
        state = state.play(agents[state.to_move].select_move(state))
    lost = state.lost
    return state.result_for(color_a), lost[-color_a] - lost[color_a], state.ply


def _job(args):
    return play(*args)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("agent", help="random albo alphabeta<d>")
    p.add_argument("opponent", help="random albo alphabeta<d>")
    p.add_argument("--games", type=int, default=500)
    p.add_argument("--opening-plies", type=int, default=4)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--workers", type=int, default=1)
    a = p.parse_args()
    jobs = [(a.agent, a.opponent, BLACK if i < a.games // 2 else WHITE, a.opening_plies, a.seed + 2 * i)
            for i in range(a.games)]
    with Pool(a.workers) as pool:
        res = pool.map(_job, jobs)
    pts = [r[0] for r in res]
    n = len(pts)
    mean = sum(pts) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in pts) / (n - 1)) if n > 1 else 0.0
    print(f"{a.agent} vs {a.opponent}, partie={n}: punkty {100 * mean:.1f}% ± {100 * 1.96 * sd / math.sqrt(n):.1f}%, "
          f"wygrane {100 * pts.count(1.0) / n:.1f}%, remisy {100 * pts.count(0.5) / n:.1f}%, "
          f"przegrane {100 * pts.count(0.0) / n:.1f}%, bilans kul {sum(r[1] for r in res) / n:+.2f}, "
          f"śr. półruchów {sum(r[2] for r in res) / n:.0f}")


if __name__ == "__main__":
    main()
