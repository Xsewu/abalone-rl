"""Ocena agenta TD(λ) według protokołu z raportu (sekcja 2.2).

Seria partii (połowa czarnymi, połowa białymi), 4 losowe półruchy otwierające,
wynik w punktach (1 / ½ / 0), odsetek remisów i średni bilans kul.
    .venv/Scripts/python.exe evaluate.py trained-agents/TDLambda/Abalone-v0_1/Abalone-v0.zip --opponent alphabeta2
"""
import argparse
import math

import numpy as np

from abalone_rl.agents.td_lambda import TDLambda
from abalone_rl.engine import BLACK, WHITE
from abalone_rl.env import AbaloneEnv


def evaluate(model, opponent: str, games: int, opening_plies: int = 4, seed: int = 0):
    points, draws, balance = [], 0, []
    for i in range(games):
        color = BLACK if i < games // 2 else WHITE
        env = AbaloneEnv(opponent=opponent, agent_color=color, opening_random_plies=opening_plies)
        obs, info = env.reset(seed=seed + i)
        terminated = env.state.is_terminal
        while not terminated:
            action, _ = model.predict(obs, deterministic=True)
            obs, _, terminated, _, info = env.step(int(action))
        points.append(info["result"])
        draws += info["result"] == 0.5
        balance.append(info["lost_opponent"] - info["lost_own"])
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
    args = parser.parse_args()
    model = TDLambda.load(args.model)
    r = evaluate(model, args.opponent, args.games, args.opening_plies, args.seed)
    print(f"przeciwnik={args.opponent} partie={args.games}: punkty {r['score']:.1%} ± {r['ci95']:.1%}, "
          f"remisy {r['draw_rate']:.1%}, bilans kul {r['marble_balance']:+.2f}")


if __name__ == "__main__":
    main()
