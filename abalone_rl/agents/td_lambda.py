"""TD(λ) na stanach po akcji (raport, sekcja 3.4) jako algorytm zgodny z SB3 / RAG-2.

Sieć V(s') ocenia planszę po ruchu agenta (125 cech z jego perspektywy).
Wybór ruchu (wzór 2):  a = argmax [ r_ag(s,a) + γ(βΦ(s'(a)) + V(s'(a))) ],  V(terminal) = 0.
Krok TD łączy kolejne stany po akcji agenta s'_t → s'_{t+1}:
    δ = r_op + r_ag + β(γΦ(s'_{t+1}) − Φ(s'_t)) + γV(s'_{t+1}) − V(s'_t),
gdzie r_op to skutek odpowiedzi przeciwnika (utracone kule, przegrana, remis),
a r_ag skutek następnego ruchu agenta (opcjonalnie minus kara za krok `step_penalty`, poza raportem).
Ślady (widok wsteczny): z ← γλz + ∇V(s'_t),
w ← w + αδz. Po ruchu eksploracyjnym aktualizacja jest pomijana, a ślady zerowane.
"""
from __future__ import annotations

from typing import Any, ClassVar, Dict, List, Optional, Sequence, Tuple, Union

import numpy as np
import torch as th
from gymnasium import spaces
from stable_baselines3.common.base_class import BaseAlgorithm

from ..engine.board import BLACK, WHITE, Move
from ..engine.game import GameState
from ..env.abalone_env import Afterstate, afterstates, terminal_reward
from ..features import OBS_SIZE, TACTICAL_SIZE, decode_observation, tactical_features


class ValueNet(th.nn.Module):
    """MLP 125 → hidden (liczba albo lista warstw) → 1, wyjście scale·tanh: V ∈ (−scale, scale).

    Ograniczenie gwarantuje, że ruch wygrywający (r_ag = 1 + c) wygrywa we wzorze (2) z każdym
    nieterminalnym, o ile γ(β + scale) < 1 + c (sprawdzane w ``TDLambda._setup_model``). Przy wyjściu
    liniowym sieć z self-play zawyżała V do ~1,4 i agent nie dobijał wygranych partii.
    """

    def __init__(self, hidden_size: Union[int, Sequence[int]] = 128, scale: float = 1.0, n_inputs: int = OBS_SIZE):
        super().__init__()
        self.scale = scale
        sizes = [n_inputs, *([hidden_size] if isinstance(hidden_size, int) else hidden_size)]
        layers = []
        for a, b in zip(sizes, sizes[1:]):  # kolejne warstwy ukryte z tanh
            layers += [th.nn.Linear(a, b), th.nn.Tanh()]
        self.net = th.nn.Sequential(*layers, th.nn.Linear(sizes[-1], 1), th.nn.Tanh())

    def forward(self, obs: th.Tensor) -> th.Tensor:
        return self.scale * self.net(obs).squeeze(-1)


class ConvValueNet(th.nn.Module):
    """Sieć splotowa na planszy 11×11 (współrzędne osiowe silnika: indeks = 11·wiersz + kolumna).

    Jądro 3×3 bez narożników (−1,−1) i (+1,+1) obejmuje dokładnie 6 sąsiadów heksagonalnych
    (przesunięcia ±1, ±10, ±11). Kanały wejścia: kule agenta, kule przeciwnika, pola grywalne.
    Po splotach: spłaszczenie → ``hidden_size`` → 1 (scale·tanh, jak w ``ValueNet``); cechy
    skalarne (utracone kule, półruch, ewentualnie cechy taktyczne) dołączane przed głową.
    """

    def __init__(self, hidden_size: int = 64, scale: float = 1.0, n_inputs: int = OBS_SIZE,
                 channels: int = 16, n_conv: int = 2):  # 32×3 był 4× wolniejszy od MLP
        super().__init__()
        from ..engine.board import PLAYABLE

        self.scale = scale
        self.register_buffer("cells", th.as_tensor(PLAYABLE))
        mask = th.ones(3, 3)
        mask[0, 0] = mask[2, 2] = 0  # wiersz−1/kolumna−1 i wiersz+1/kolumna+1 nie są sąsiadami
        self.register_buffer("mask", mask)
        self.convs = th.nn.ModuleList(
            th.nn.Conv2d(3 if i == 0 else channels, channels, 3, padding=1) for i in range(n_conv))
        n_extra = n_inputs - 122
        self.head = th.nn.Sequential(
            th.nn.Linear(channels * 121 + n_extra, hidden_size), th.nn.Tanh(),
            th.nn.Linear(hidden_size, 1), th.nn.Tanh())

    def forward(self, obs: th.Tensor) -> th.Tensor:
        flat = obs.reshape(-1, obs.shape[-1])
        planes = flat.new_zeros(len(flat), 3, 121)
        planes[:, 0, self.cells] = flat[:, :61]
        planes[:, 1, self.cells] = flat[:, 61:122]
        planes[:, 2, self.cells] = 1.0
        x = planes.view(-1, 3, 11, 11)
        for conv in self.convs:
            x = th.tanh(th.nn.functional.conv2d(x, conv.weight * self.mask, conv.bias, padding=1))
        v = self.head(th.cat([x.flatten(1), flat[:, 122:]], dim=1))
        return self.scale * v.reshape(obs.shape[:-1])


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
        hidden_size: Union[int, Sequence[int]] = 128,
        self_play: bool = False,
        value_scale: float = 1.0,
        step_penalty: float = 0.0,
        tactical: bool = False,
        final_learning_rate: Optional[float] = None,
        net: str = "mlp",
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
        self.self_play = self_play  # przeciwnikiem jest bieżący model (zachłannie), etap 3
        self.value_scale = value_scale  # zakres V; większy przy dużym capture_reward
        self.step_penalty = step_penalty  # kara za każdy krok agenta (zachęta do szybkiego rozstrzygnięcia)
        self.tactical = tactical  # wejście sieci: 125 cech + 8 cech taktycznych (wariant spoza raportu)
        self.final_learning_rate = final_learning_rate  # α maleje liniowo do tej wartości (None = stałe α)
        self.net = net  # "mlp" (raport) albo "conv" (sieć splotowa na planszy heksagonalnej)
        self.search_depth = 1  # 2 = przeszukiwanie przy grze (ocena); trening zawsze wzorem (2)
        if _init_setup_model:
            self._setup_model()

    def _setup_model(self) -> None:
        self._setup_lr_schedule()
        a0, a1 = self.learning_rate, getattr(self, "final_learning_rate", None)
        if a1 is not None and not callable(a0):
            self.lr_schedule = lambda remaining: a1 + (a0 - a1) * remaining  # remaining: 1 → 0
        self.set_random_seed(self.seed)
        self._rng = np.random.default_rng(self.seed)
        if self.gamma * (self.beta + self.value_scale) >= 1 + self.capture_reward:
            raise ValueError("value_scale za duże: ruch wygrywający musi mieć wyższą ocenę niż każdy inny "
                             f"(wymagane γ(β + value_scale) < 1 + capture_reward)")
        n_inputs = OBS_SIZE + (TACTICAL_SIZE if self.tactical else 0)
        net_cls = ConvValueNet if getattr(self, "net", "mlp") == "conv" else ValueNet
        self.policy = net_cls(self.hidden_size, self.value_scale, n_inputs).to(self.device)

    def _excluded_save_params(self) -> List[str]:
        return super()._excluded_save_params() + ["_rng"]

    # --- wybór ruchu ----------------------------------------------------------------
    def _net_input(self, obs: np.ndarray) -> th.Tensor:
        """Obserwacje (N, 125) lub (125,) → wejście sieci (z cechami taktycznymi, jeśli włączone)."""
        if getattr(self, "tactical", False):  # starsze zapisane modele nie mają atrybutu
            tac = tactical_features(obs)
            obs = np.concatenate([obs.reshape(len(tac), -1), tac], axis=1).reshape(*obs.shape[:-1], -1)
        return th.as_tensor(obs, device=self.device)

    def _values(self, cands: List[Afterstate]) -> np.ndarray:
        obs = self._net_input(np.stack([c.observation for c in cands]))
        with th.no_grad():
            v = self.policy(obs).cpu().numpy()
        terminal = np.array([c.terminal for c in cands])
        return np.where(terminal, 0.0, v)

    def _eq2_scores(self, cands: List[Afterstate]) -> np.ndarray:
        """Wzór (2): r_ag + γ(βΦ(s') + V(s'))."""
        rewards = np.array([c.reward for c in cands])
        phis = np.array([c.potential for c in cands])
        return rewards + self.gamma * (self.beta * phis + self._values(cands))

    def _search_scores(self, state: GameState, cands: List[Afterstate]) -> np.ndarray:
        """Wariant z przeszukiwaniem na 2 półruchy (tylko gra, nie trening): V(s') we wzorze (2)
        zastępuje −(najlepsza ocena odpowiedzi przeciwnika według tego samego wzoru i modelu)."""
        me = state.to_move
        moves = state.legal_moves()
        replies = [None if c.terminal else afterstates(state.play(m), -me, self.capture_reward, self.draw_reward)
                   for c, m in zip(cands, moves)]
        flat = [r for rs in replies if rs for r in rs]
        opp_scores = self._eq2_scores(flat) if flat else np.array([])
        scores, k = np.empty(len(cands)), 0
        for i, (c, rs) in enumerate(zip(cands, replies)):
            if not rs:  # ruch kończy partię (albo przeciwnik nie ma ruchu)
                scores[i] = c.reward
                continue
            best_reply = opp_scores[k:k + len(rs)].max()
            k += len(rs)
            scores[i] = c.reward + self.gamma * (self.beta * c.potential - best_reply)
        return scores

    def _choose(self, cands: List[Afterstate], explore: bool, state: Optional[GameState] = None) -> Tuple[Afterstate, bool]:
        """Ruch ε-zachłanny według wzoru (2); zwraca też, czy był eksploracyjny.

        Przy ``search_depth`` = 2 i podanym ``state`` ruchy zachłanne wybiera przeszukiwanie.
        """
        if explore and self._rng.random() < self.epsilon:
            return cands[self._rng.integers(len(cands))], True
        if state is not None and getattr(self, "search_depth", 1) >= 2:
            scores = self._search_scores(state, cands)
        else:
            scores = self._eq2_scores(cands)
        return cands[int(np.argmax(scores))], False

    def select_move(self, state: GameState) -> Move:
        """Interfejs agenta (jak ``AlphaBetaAgent``): zachłanny ruch według wzoru (2) dla gracza na ruchu.

        Pozwala użyć zapisanego modelu jako zamrożonego przeciwnika (etap 3 treningu).
        """
        cands = afterstates(state, state.to_move, self.capture_reward, self.draw_reward)
        chosen, _ = self._choose(cands, explore=False, state=state)
        # afterstates zachowuje kolejność legal_moves
        return state.legal_moves()[next(i for i, c in enumerate(cands) if c is chosen)]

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
            actions.append(self._choose(cands, explore=not deterministic, state=game)[0].action)
        actions = np.array(actions)
        return (actions[0] if obs.ndim == 1 else actions), state

    # --- uczenie -----------------------------------------------------------------------
    def _td_update(self, prev_obs: np.ndarray, target_without_v: float, next_value: float,
                   traces: List[th.Tensor]) -> float:
        params = list(self.policy.parameters())
        v_prev = self.policy(self._net_input(prev_obs))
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
        if getattr(self, "self_play", False):
            env.set_opponent(self)
        step_penalty = getattr(self, "step_penalty", 0.0)  # starsze zapisane modele nie mają atrybutu
        results: List[float] = []
        stop = False
        while self.num_timesteps < total_timesteps and not stop:
            env.progress = 1.0 - self._current_progress_remaining  # harmonogram startów z puli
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
                        self._td_update(prev.observation, r_op + chosen.reward + shaping - step_penalty, next_v, traces)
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
                    r_op += terminal_reward(env.state, me, self.draw_reward)  # r_remis algorytmu, nie env
                    self._td_update(chosen.observation, r_op - self.beta * chosen.potential - step_penalty, 0.0, traces)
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
