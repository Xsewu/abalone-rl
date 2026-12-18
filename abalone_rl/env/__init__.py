from pathlib import Path

import gymnasium as gym

from .abalone_env import AbaloneEnv, Afterstate, afterstates, make_opponent
from .actions import ACTIONS, N_ACTIONS, decode, encode

ENV_ID = "Abalone-v0"
# Etapy treningu z raportu: narzędzie RAG-2 tworzy env przez gym.make(id) bez parametrów,
# więc każdy przeciwnik ma własne id.
ENV_IDS = {ENV_ID: "random", "Abalone-AB2-v0": "alphabeta2"}
# Te same etapy ze startami z puli końcówek i środka partii (experiments/build_positions.py).
POSITIONS = str(Path(__file__).resolve().parents[2] / "data" / "positions.npz")
# Etap 3: zamrożona wcześniejsza wersja modelu (ścieżka w zmiennej ABALONE_FROZEN_MODEL).
POOL_ENV_IDS = {"Abalone-Pool-v0": "random", "Abalone-AB2-Pool-v0": "alphabeta2", "Abalone-Frozen-Pool-v0": "frozen"}

# Bez max_episode_steps: remis po MAX_PLIES półruchach jest końcem partii, nie obcięciem.
for _env_id, _opponent in ENV_IDS.items():
    if _env_id not in gym.registry:
        gym.register(id=_env_id, entry_point="abalone_rl.env.abalone_env:AbaloneEnv",
                     kwargs={"opponent": _opponent})
for _env_id, _opponent in POOL_ENV_IDS.items():
    if _env_id not in gym.registry:
        gym.register(id=_env_id, entry_point="abalone_rl.env.abalone_env:AbaloneEnv",
                     kwargs={"opponent": _opponent, "positions": POSITIONS})

__all__ = ["AbaloneEnv", "Afterstate", "make_opponent", "ACTIONS", "N_ACTIONS", "decode", "encode", "ENV_ID"]
