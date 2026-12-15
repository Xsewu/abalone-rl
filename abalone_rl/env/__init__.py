import gymnasium as gym

from .abalone_env import AbaloneEnv, Afterstate, afterstates, make_opponent
from .actions import ACTIONS, N_ACTIONS, decode, encode

ENV_ID = "Abalone-v0"
# Etapy treningu z raportu: narzędzie RAG-2 tworzy env przez gym.make(id) bez parametrów,
# więc każdy przeciwnik ma własne id.
ENV_IDS = {ENV_ID: "random", "Abalone-AB2-v0": "alphabeta2"}

# Bez max_episode_steps: remis po 200 półruchach jest końcem partii, nie obcięciem.
for _env_id, _opponent in ENV_IDS.items():
    if _env_id not in gym.registry:
        gym.register(id=_env_id, entry_point="abalone_rl.env.abalone_env:AbaloneEnv",
                     kwargs={"opponent": _opponent})

__all__ = ["AbaloneEnv", "Afterstate", "make_opponent", "ACTIONS", "N_ACTIONS", "decode", "encode", "ENV_ID"]
