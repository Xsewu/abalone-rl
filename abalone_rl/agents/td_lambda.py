"""TD(λ) na stanach po akcji (raport, sekcja 3.4) jako algorytm zgodny z SB3 / RAG-2.

Sieć V(s') ocenia planszę po ruchu agenta (125 cech z jego perspektywy).
Wybór ruchu (wzór 2):  a = argmax [ r_ag(s,a) + γ(βΦ(s'(a)) + V(s'(a))) ],  V(terminal) = 0.
Krok TD łączy kolejne stany po akcji agenta s'_t → s'_{t+1}:
    δ = r_op + r_ag + β(γΦ(s'_{t+1}) − Φ(s'_t)) + γV(s'_{t+1}) − V(s'_t),
gdzie r_op to skutek odpowiedzi przeciwnika (utracone kule, przegrana, remis),
a r_ag skutek następnego ruchu agenta. Ślady (widok wsteczny): z ← γλz + ∇V(s'_t),
w ← w + αδz. Po ruchu eksploracyjnym aktualizacja jest pomijana, a ślady zerowane.
"""
from __future__ import annotations

from typing import Any, ClassVar, Dict, List, Optional, Tuple

import numpy as np
import torch as th
from gymnasium import spaces
from stable_baselines3.common.base_class import BaseAlgorithm

from ..engine.board import BLACK, WHITE
from ..engine.game import GameState
from ..env.abalone_env import Afterstate, afterstates
from ..features import OBS_SIZE, decode_observation


class ValueNet(th.nn.Module):
    """MLP 125 → hidden → 1 z liniowym wyjściem (nagrody i Φ wychodzą poza [0, 1])."""

    def __init__(self, hidden_size: int = 128):
        super().__init__()
        self.net = th.nn.Sequential(
            th.nn.Linear(OBS_SIZE, hidden_size), th.nn.Tanh(), th.nn.Linear(hidden_size, 1)
        )

    def forward(self, obs: th.Tensor) -> th.Tensor:
        return self.net(obs).squeeze(-1)


class TDLambda(BaseAlgorithm):
    policy_aliases: ClassVar[Dict[str, Any]] = {"MlpPolicy": ValueNet}

    def __init__(
        self,
        policy: Any = "MlpPolicy",
        env: Any = None,
        learning_rate: float = 1e-3,
        lambda_: float = 0.7,
        gamma: float = 0.99,
        beta: float = 0.05,
        epsilon: float = 0.1,
        capture_reward: float = 0.1,
        draw_reward: float = 0.0,
        hidden_size: int = 128,
        tensorboard_log: Optional[str] = None,
        verbose: int = 0,
        device: str = "cpu",
        seed: Optional[int] = None,
        _init_setup_model: bool = True,
    ):
        super().__init__(
            policy,
            env,
            learning_rate,
            tensorboard_log=tensorboard_log,
            verbose=verbose,
            device=device,
            seed=seed,
            supported_action_spaces=(spaces.Discrete,),
        )
        self.lambda_ = lambda_
        self.gamma = gamma
        self.beta = beta
        self.epsilon = epsilon
        self.capture_reward = capture_reward
        self.draw_reward = draw_reward
        self.hidden_size = hidden_size
        if _init_setup_model:
            self._setup_model()

    def _setup_model(self) -> None:
        self._setup_lr_schedule()
        self.set_random_seed(self.seed)
        self._rng = np.random.default_rng(self.seed)
        self.policy = ValueNet(self.hidden_size).to(self.device)

    def _excluded_save_params(self) -> List[str]:
        return super()._excluded_save_params() + ["_rng"]

    # --- wybór ruchu ----------------------------------------------------------------
    def _values(self, cands: List[Afterstate]) -> np.ndarray:
        obs = th.as_tensor(np.stack([c.observation for c in cands]), device=self.device)
        with th.no_grad():
            v = self.policy(obs).cpu().numpy()
        terminal = np.array([c.terminal for c in cands])
        return np.where(terminal, 0.0, v)

    def _choose(self, cands: List[Afterstate], explore: bool) -> Tuple[Afterstate, bool]:
        """Ruch ε-zachłanny według wzoru (2); zwraca też, czy był eksploracyjny."""
        if explore and self._rng.random() < self.epsilon:
            return cands[self._rng.integers(len(cands))], True
        rewards = np.array([c.reward for c in cands])
        phis = np.array([c.potential for c in cands])
        scores = rewards + self.gamma * (self.beta * phis + self._values(cands))
        return cands[int(np.argmax(scores))], False

    def predict(self, observation, state=None, episode_start=None, deterministic: bool = False):
        """Ruch dla obserwacji 125 cech (pojedynczej lub w partii) bez dostępu do środowiska.

        Pozycję odtwarza się z obserwacji w układzie kanonicznym, w którym agent gra czarnymi.
        """
        obs = np.asarray(observation, dtype=np.float32)
        batch = obs.reshape(-1, OBS_SIZE)
        actions = []
        for row in batch:
            board, lost_own, lost_opp, ply = decode_observation(row)
            game = GameState(board=tuple(board), to_move=BLACK,
                             captured=((BLACK, lost_own), (WHITE, lost_opp)), ply=ply)
            cands = afterstates(game, BLACK, self.capture_reward, self.draw_reward)
            actions.append(self._choose(cands, explore=not deterministic)[0].action)
        actions = np.array(actions)
        return (actions[0] if obs.ndim == 1 else actions), state

    # --- uczenie -----------------------------------------------------------------------
    def _td_update(self, prev_obs: np.ndarray, target_without_v: float, next_value: float,
                   traces: List[th.Tensor]) -> float:
        params = list(self.policy.parameters())
        v_prev = self.policy(th.as_tensor(prev_obs, device=self.device))
        grads = th.autograd.grad(v_prev, params)
        delta = target_without_v + self.gamma * next_value - float(v_prev)
        lr = self.lr_schedule(self._current_progress_remaining)
        with th.no_grad():
            for p, z, g in zip(params, traces, grads):
                z.mul_(self.gamma * self.lambda_).add_(g)
                p.add_(lr * delta * z)
        return delta

    def learn(self, total_timesteps: int, callback=None, log_interval: int = 10,
              tb_log_name: str = "TDLambda", reset_num_timesteps: bool = True, progress_bar: bool = False):
        total_timesteps, callback = self._setup_learn(
            total_timesteps, callback, reset_num_timesteps, tb_log_name, progress_bar
        )
        callback.on_training_start(locals(), globals())
        env = self.env.envs[0].unwrapped  # AbaloneEnv: potrzebny stan gry, nie tylko obserwacja
        results: List[float] = []
        stop = False
        while self.num_timesteps < total_timesteps and not stop:
            env.reset(seed=int(self._rng.integers(2**31)))
            me = env.agent_color
            traces = [th.zeros_like(p) for p in self.policy.parameters()]
            prev: Optional[Afterstate] = None
            r_op = 0.0
            while True:
                cands = afterstates(env.state, me, self.capture_reward, self.draw_reward)
                chosen, explored = self._choose(cands, explore=True)
                if prev is not None:
                    if explored and not chosen.terminal:
                        for z in traces:
                            z.zero_()
                    else:
                        shaping = self.beta * (self.gamma * chosen.potential - prev.potential)
                        next_v = 0.0 if chosen.terminal else float(self._values([chosen])[0])
                        self._td_update(prev.observation, r_op + chosen.reward + shaping, next_v, traces)
                lost_before = env.state.lost[me]
                _, _, terminated, _, info = env.step(chosen.action)
                self.num_timesteps += 1
                self._update_current_progress_remaining(self.num_timesteps, total_timesteps)
                if not callback.on_step():
                    stop = True
                if chosen.terminal:
                    break
                # skutek odpowiedzi przeciwnika (r_op) dla przejścia z chosen do kolejnego stanu po akcji
                r_op = -self.capture_reward * (info["lost_own"] - lost_before)
                if terminated:  # przeciwnik zakończył partię: ostatni stan po akcji dostaje wynik
                    r_op += env._terminal_reward()
                    self._td_update(chosen.observation, r_op - self.beta * chosen.potential, 0.0, traces)
                    break
                prev = chosen
                if stop:
                    break
            if env.state.is_terminal:
                results.append(env.state.result_for(me))
                if log_interval and len(results) % log_interval == 0:
                    recent = results[-100:]
                    self.logger.record("rollout/score", float(np.mean(recent)))
                    self.logger.record("rollout/draw_rate", float(np.mean([r == 0.5 for r in recent])))
                    self.logger.record("time/episodes", len(results))
                    self.logger.dump(step=self.num_timesteps)
        callback.on_training_end()
        return self
