"""Ocena agenta TD(λ) według protokołu z raportu (sekcja 2.2).

Seria partii (połowa czarnymi, połowa białymi), 4 losowe półruchy otwierające,
wynik w punktach (1 / ½ / 0), odsetek remisów i średni bilans kul.
    .venv/Scripts/python.exe evaluate.py trained-agents/TDLambda/Abalone-v0_1/Abalone-v0.zip --opponent alphabeta2
"""
import argparse
import math
from multiprocessing import Pool

import numpy as np

from abalone_rl.agents.td_lambda import TDLambda
from abalone_rl.engine import BLACK, WHITE
from abalone_rl.env import AbaloneEnv


def play(model, opponent: str, color: int, opening_plies: int, seed: int):
    """Jedna partia od pozycji standardowej; zwraca (punkty, bilans kul)."""
    env = AbaloneEnv(opponent=opponent, agent_color=color, opening_random_plies=opening_plies)
    obs, info = env.reset(seed=seed)
    terminated = env.state.is_terminal
    while not terminated:
        action, _ = model.predict(obs, deterministic=True)
        obs, _, terminated, _, info = env.step(int(action))
    return info["result"], info["lost_opponent"] - info["lost_own"]


_worker_model = None


def _load(path, search_depth):
    model = TDLambda.load(path)
    model.search_depth = search_depth
    return model


def _play_in_worker(args):
    global _worker_model
    path, search_depth, *rest = args
    if _worker_model is None:
        _worker_model = _load(path, search_depth)
    return play(_worker_model, *rest)


def evaluate(model, opponent: str, games: int, opening_plies: int = 4, seed: int = 0, workers: int = 1,
             search_depth: int = 1):
    """``model`` to obiekt TDLambda albo (przy ``workers`` > 1) ścieżka do .zip.

    ``search_depth`` = 2 włącza przeszukiwanie przy wyborze ruchu (wariant spoza raportu).
    """
    jobs = [(opponent, BLACK if i < games // 2 else WHITE, opening_plies, seed + i) for i in range(games)]
    if workers > 1:
        with Pool(workers) as pool:
            results = pool.map(_play_in_worker, [(model, search_depth, *j) for j in jobs])
    else:
        if isinstance(model, str):
            model = _load(model, search_depth)
        results = [play(model, *j) for j in jobs]
    points = [r[0] for r in results]
    balance = [r[1] for r in results]
    draws = sum(p == 0.5 for p in points)
    score = float(np.mean(points))
    ci = 1.96 * float(np.std(points, ddof=1)) / math.sqrt(games) if games > 1 else 0.0
    return {"score": score, "ci95": ci, "draw_rate": draws / games, "marble_balance": float(np.mean(balance))}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", help="ścieżka do .zip zapisanego modelu TDLambda")
    parser.add_argument("--opponent", default="random", help="random | alphabeta1 | alphabeta2 | alphabeta3")
    parser.add_argument("--games", type=int, default=500)
    parser.add_argument("--opening-plies", type=int, default=4)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--workers", type=int, default=1, help="liczba procesów (partie są niezależne)")
    parser.add_argument("--search-depth", type=int, default=1, choices=(1, 2),
                        help="2 = przeszukiwanie na 2 półruchy przy grze (wariant spoza raportu)")
    args = parser.parse_args()
    r = evaluate(args.model, args.opponent, args.games, args.opening_plies, args.seed, args.workers,
                 args.search_depth)
    print(f"przeciwnik={args.opponent} partie={args.games}: punkty {r['score']:.1%} ± {r['ci95']:.1%}, "
          f"wygrane {r['score'] - r['draw_rate'] / 2:.1%}, remisy {r['draw_rate']:.1%}, "
          f"przegrane {1 - r['score'] - r['draw_rate'] / 2:.1%}, bilans kul {r['marble_balance']:+.2f}")


if __name__ == "__main__":
    main()
