"""Pula pozycji startowych do treningu: środek partii i końcówki.

Partie AlphaBeta vs AlphaBeta (głębokość każdej strony losowana z --depths)
z ułamkiem --random losowych ruchów. Zapisywane są unikalne, nieterminalne pozycje:
- środek partii: półruch 20–60,
- końcówka: każdy gracz stracił 3–5 kul, najpóźniej 40 półruchów przed remisem
  (do remisu zostaje agentowi co najmniej 20 ruchów).

    .venv/Scripts/python.exe experiments/build_positions.py --games 4000
"""
from __future__ import annotations

import argparse
import random
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from abalone_rl.agents.baselines import AlphaBetaAgent  # noqa: E402
from abalone_rl.engine.board import BLACK, WHITE  # noqa: E402
from abalone_rl.engine.game import MAX_PLIES, GameState  # noqa: E402
from abalone_rl.env.abalone_env import load_positions  # noqa: E402

MID_PLIES = (20, 60)
END_LOST = (3, 5)
END_MAX_PLY = MAX_PLIES - 40


def kind(state: GameState):
    if state.is_terminal:
        return None
    lost = state.lost.values()
    if END_LOST[0] <= min(lost) and max(lost) <= END_LOST[1]:
        return "end" if state.ply <= END_MAX_PLY else None
    if MID_PLIES[0] <= state.ply <= MID_PLIES[1]:
        return "mid"
    return None


def play_game(args):
    seed, depths, random_prob = args
    rng = random.Random(seed)
    agents = {c: AlphaBetaAgent(rng.choice(depths), seed=rng.randrange(2**31)) for c in (BLACK, WHITE)}
    state, found = GameState(), []
    while not state.is_terminal:
        moves = state.legal_moves()
        move = rng.choice(moves) if rng.random() < random_prob else agents[state.to_move].select_move(state)
        state = state.play(move)
        k = kind(state)
        if k:
            found.append((k, state.board, state.to_move, state.lost[BLACK], state.lost[WHITE], state.ply))
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--games", type=int, default=4000)
    parser.add_argument("--depths", type=int, nargs="+", default=[1, 2])
    parser.add_argument("--random", type=float, default=0.1)
    parser.add_argument("--workers", type=int, default=None)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", default="data/positions.npz")
    args = parser.parse_args()

    unique = {"mid": {}, "end": {}}
    jobs = [(args.seed * 1_000_003 + g, args.depths, args.random) for g in range(args.games)]
    with Pool(args.workers) as pool:
        for i, found in enumerate(pool.imap_unordered(play_game, jobs, chunksize=4), 1):
            for k, board, to_move, lb, lw, ply in found:
                unique[k].setdefault((board, to_move, lb, lw), (board, to_move, lb, lw, ply))
            if i % 200 == 0:
                print(f"{i}/{args.games} partii: środek {len(unique['mid'])}, końcówki {len(unique['end'])}", flush=True)

    out = {}
    for k, positions in unique.items():
        rows = list(positions.values())
        out[f"{k}_board"] = np.array([r[0] for r in rows], dtype=np.int8).reshape(-1, 121)
        for j, f in enumerate(("to_move", "lost_black", "lost_white", "ply"), 1):
            out[f"{k}_{f}"] = np.array([r[j] for r in rows], dtype=np.int16)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(args.out, **out)

    # samokontrola: pozycje odtwarzają się jako nieterminalne stany z właściwą kategorią
    for k in ("mid", "end"):
        states = load_positions(args.out, k)
        assert all(kind(s) == k for s in states), k
        print(f"{k}: {len(states)} pozycji")
    print(f"Zapisano {args.out}")


if __name__ == "__main__":
    main()
