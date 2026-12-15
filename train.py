"""Trening przez narzędzie RAG-2 z zarejestrowanym środowiskiem Abalone-v0.

Uruchamiać z katalogu głównego repozytorium (hiperparametry: ``hyperparams/{ALGO}.yml``):
    .venv/Scripts/python.exe train.py --env Abalone-v0 --algo MaskablePPO --n-timesteps 100000
Argumenty jak w ``rag-2-ai-training-tool/train.py``.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "rag-2-ai-training-tool"))
sys.path.insert(0, str(ROOT))

import abalone_rl.env  # noqa: E402,F401  rejestruje Abalone-v0
from abalone_rl.agents.td_lambda import TDLambda  # noqa: E402
from src.train import train  # noqa: E402  pakiet narzędzia RAG-2
from src.utils import ALGORITHMS  # noqa: E402

ALGORITHMS["TDLambda"] = TDLambda  # parser --algo budowany jest dopiero w train()

if __name__ == "__main__":
    train()
