"""Środowisko Gymnasium: agent gra jednym kolorem, przeciwnik odpowiada wewnątrz ``step()``.

Jeden krok środowiska = ruch agenta + odpowiedź przeciwnika (dwa półruchy).
Obserwacja i akcje są w układzie agenta (``features.observation``, ``actions``).

Nagroda kroku (perspektywa agenta):
    c·(zbite przez agenta − utracone) + R_koniec + β(γΦ(s_{t+1}) − Φ(s_t)),
gdzie Φ liczone jest na stanach, w których agent ma ruch, a dla stanu końcowego Φ = 0.
Algorytm TD(λ) na stanach po akcji liczy własne nagrody z danych silnika
(``legal_afterstates``, ``info``), więc ta nagroda służy głównie algorytmom SB3.

Remis po 200 półruchach to zwykłe zakończenie partii (``terminated=True``), nie
obcięcie — środowiska nie rejestruje się z ``max_episode_steps``.
"""
from __future__ import annotations

import random
from typing import Any, Dict, List, NamedTuple, Optional, Union

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from ..agents import AlphaBetaAgent, RandomAgent
from ..engine.board import BLACK, WHITE, Move, apply_move
from ..engine.game import GameState
from ..features import OBS_SIZE, observation, potential
from .actions import N_ACTIONS, decode, encode

OpponentSpec = Union[str, Any]


def make_opponent(spec: OpponentSpec, seed: Optional[int] = None):
    """'random', 'alphabeta1'..'alphabeta3' albo gotowy obiekt z metodą ``select_move(state)``."""
    if not isinstance(spec, str):
        return spec
    if spec == "random":
        return RandomAgent(seed)
    if spec.startswith("alphabeta"):
        return AlphaBetaAgent(depth=int(spec[len("alphabeta"):] or 2), seed=seed)
    raise ValueError(f"Nieznany przeciwnik: {spec}")


class Afterstate(NamedTuple):
    """Kandydat do wyboru ruchu w TD(λ): akcja i stan po niej, z perspektywy agenta."""

    action: int
    observation: np.ndarray
    reward: float      # r_ag: c·zbicie + ewentualnie +1 / r_remis, jeśli ruch kończy partię
    terminal: bool
    potential: float   # Φ(s'(a)); 0 dla stanu końcowego


def terminal_reward(state: GameState, player: int, draw_reward: float) -> float:
    """R_koniec z perspektywy gracza: +1 / −1 / r_remis, 0 gdy partia trwa."""
    if not state.is_terminal:
        return 0.0
    if state.winner is None:
        return draw_reward
    return 1.0 if state.winner == player else -1.0


def afterstates(state: GameState, player: int, capture_reward: float, draw_reward: float) -> List[Afterstate]:
    """Legalne ruchy ``player`` (musi mieć ruch) ze stanami po akcji z jego perspektywy."""
    result = []
    for move in state.legal_moves():
        after = state.play(move)
        terminal = after.is_terminal
        result.append(
            Afterstate(
                action=encode(move.marbles, move.direction, player),
                observation=observation(after, player),
                reward=capture_reward * move.captured + terminal_reward(after, player, draw_reward),
                terminal=terminal,
                potential=0.0 if terminal else potential(after.board, player),
            )
        )
    return result


class AbaloneEnv(gym.Env):
    metadata = {"render_modes": ["ansi"]}

    def __init__(
        self,
        opponent: OpponentSpec = "random",
        agent_color: Optional[int] = None,
        opening_random_plies: int = 0,
        capture_reward: float = 0.1,
        draw_reward: float = 0.0,
        beta: float = 0.05,
        gamma: float = 0.99,
        render_mode: Optional[str] = None,
    ):
        super().__init__()
        self.observation_space = spaces.Box(0.0, 1.0, shape=(OBS_SIZE,), dtype=np.float32)
        self.action_space = spaces.Discrete(N_ACTIONS)
        self.opponent_spec = opponent
        self.fixed_color = agent_color
        self.opening_random_plies = opening_random_plies
        self.capture_reward = capture_reward
        self.draw_reward = draw_reward
        self.beta = beta
        self.gamma = gamma
        self.render_mode = render_mode

        self._rng = random.Random()
        self.opponent = make_opponent(opponent)
        self.state = GameState()
        self.agent_color = BLACK

    # --- konfiguracja ----------------------------------------------------------
    def set_opponent(self, opponent: OpponentSpec) -> None:
        """Podmiana przeciwnika między etapami treningu (np. z callbacku przez ``env_method``)."""
        self.opponent_spec = opponent
        self.opponent = make_opponent(opponent, self._rng.randrange(2**31))

    # --- API Gymnasium ------------------------------------------------------------
    def reset(self, *, seed: Optional[int] = None, options: Optional[Dict[str, Any]] = None):
        super().reset(seed=seed)
        if seed is not None:
            self._rng.seed(seed)
            self.opponent = make_opponent(self.opponent_spec, self._rng.randrange(2**31))
        options = options or {}
        color = options.get("agent_color", self.fixed_color)
        self.agent_color = color if color is not None else self._rng.choice((BLACK, WHITE))
        self.state = options.get("state") or GameState()

        for _ in range(options.get("opening_random_plies", self.opening_random_plies)):
            if self.state.is_terminal:
                break
            self.state = self.state.play(self._rng.choice(self.state.legal_moves()))
        if not self.state.is_terminal and self.state.to_move != self.agent_color:
            self.state = self.state.play(self.opponent.select_move(self.state))
        return self._obs(), self._info()

    def step(self, action: int):
        if self.state.is_terminal:
            raise RuntimeError("Partia zakończona — wywołaj reset()")
        me = self.agent_color
        phi_before = potential(self.state.board, me)
        lost_before = self.state.lost

        move = self._move_from_action(int(action))
        self.state = self.state.play(move)
        if not self.state.is_terminal:
            self.state = self.state.play(self.opponent.select_move(self.state))

        lost = self.state.lost
        reward = self.capture_reward * (
            (lost[-me] - lost_before[-me]) - (lost[me] - lost_before[me])
        )
        terminated = self.state.is_terminal
        phi_after = 0.0 if terminated else potential(self.state.board, me)
        reward += self._terminal_reward() + self.beta * (self.gamma * phi_after - phi_before)
        return self._obs(), float(reward), terminated, False, self._info()

    def render(self):
        from ..engine.board import render

        return render(self.state.board)

    # --- maski i stany po akcji ------------------------------------------------------
    def action_masks(self) -> np.ndarray:
        """Maska legalnych akcji (konwencja MaskablePPO z sb3-contrib)."""
        mask = np.zeros(N_ACTIONS, dtype=bool)
        if self.state.is_terminal or self.state.to_move != self.agent_color:
            return mask
        for move in self.state.legal_moves():
            mask[encode(move.marbles, move.direction, self.agent_color)] = True
        return mask

    def legal_afterstates(self) -> List[Afterstate]:
        """Wszystkie legalne ruchy agenta z obserwacjami stanów po akcji."""
        return afterstates(self.state, self.agent_color, self.capture_reward, self.draw_reward)

    # --- pomocnicze -------------------------------------------------------------------
    def _move_from_action(self, action: int) -> Move:
        marbles, direction = decode(action, self.agent_color)
        outcome = apply_move(self.state.board, marbles, direction, self.agent_color)
        if outcome is None:
            raise ValueError(f"Nielegalna akcja {action}; używaj action_masks()")
        new_board, captured, is_push = outcome
        return Move(marbles, direction, captured, is_push, tuple(new_board))

    def _terminal_reward(self) -> float:
        return terminal_reward(self.state, self.agent_color, self.draw_reward)

    def _obs(self) -> np.ndarray:
        return observation(self.state, self.agent_color)

    def _info(self) -> Dict[str, Any]:
        lost = self.state.lost
        info: Dict[str, Any] = {
            "agent_color": self.agent_color,
            "ply": self.state.ply,
            "lost_own": lost[self.agent_color],
            "lost_opponent": lost[-self.agent_color],
        }
        if self.state.is_terminal:
            info["result"] = self.state.result_for(self.agent_color)
            info["winner"] = self.state.winner
        return info
