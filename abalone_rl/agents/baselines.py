"""Agenci bazowi: losowy i AlphaBeta z ręcznie zdefiniowaną funkcją oceny."""
from __future__ import annotations

import math
import random
from typing import List, Optional, Sequence, Tuple

from ..engine.board import PLAYABLE, Move, legal_moves
from ..engine.game import WIN_CAPTURES, GameState

INITIAL_MARBLES = 14
CENTER = 60  # E5


def _hex_distance(a: int, b: int) -> int:
    ra, ca = divmod(a, 11)
    rb, cb = divmod(b, 11)
    dr, dc = ra - rb, ca - cb
    return max(abs(dr), abs(dc), abs(dr + dc))


DISTANCE_FROM_CENTER = {i: _hex_distance(i, CENTER) for i in PLAYABLE}


class RandomAgent:
    """Wybiera jednostajnie losowy legalny ruch."""

    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)

    def select_move(self, state: GameState) -> Move:
        return self.rng.choice(state.legal_moves())


class AlphaBetaAgent:
    """Przeszukiwanie negamax z odcięciami alfa-beta do zadanej głębokości (w półruchach).

    Funkcja oceny (z perspektywy gracza na ruchu): przewaga liczby kul,
    premia za bliskość środka planszy i za spójność grup. Remisy w ocenie
    rozstrzyga losowa kolejność ruchów (``seed``), więc partie się różnią.
    """

    WIN_SCORE = 1000.0
    MARBLE = 1.0
    CENTER_WEIGHT = 0.05  # premia za kulę w środku, maleje o 0,01 na pierścień
    COHESION = 0.02       # premia za każdego sąsiada tego samego koloru

    def __init__(self, depth: int = 2, seed: Optional[int] = None):
        if depth < 1:
            raise ValueError("Głębokość musi wynosić co najmniej 1")
        self.depth = depth
        self.rng = random.Random(seed)
        self._base = {i: self.MARBLE + max(0.0, self.CENTER_WEIGHT - 0.01 * DISTANCE_FROM_CENTER[i]) for i in PLAYABLE}

    # --- ocena -----------------------------------------------------------
    def evaluate(self, board: Sequence[int], player: int) -> float:
        # spójność liczona po parach sąsiadów (3 kierunki "do przodu"), każda para daje premię obu kulom
        base, pair = self._base, 2 * self.COHESION
        own = opp = 0
        score = 0.0
        for idx in PLAYABLE:
            piece = board[idx]
            if piece == player:
                own += 1
                score += base[idx] + pair * ((board[idx + 1] == piece) + (board[idx + 10] == piece) + (board[idx + 11] == piece))
            elif piece == -player:
                opp += 1
                score -= base[idx] + pair * ((board[idx + 1] == piece) + (board[idx + 10] == piece) + (board[idx + 11] == piece))
        if opp <= INITIAL_MARBLES - WIN_CAPTURES:
            return self.WIN_SCORE
        if own <= INITIAL_MARBLES - WIN_CAPTURES:
            return -self.WIN_SCORE
        return score

    # --- przeszukiwanie -------------------------------------------------------
    @staticmethod
    def _order_key(move: Move) -> Tuple[int, int, int]:
        center_gain = sum(
            DISTANCE_FROM_CENTER[i] - DISTANCE_FROM_CENTER[i + move.direction] for i in move.marbles
        )
        return (move.captured, int(move.is_push), center_gain)

    def _ordered(self, moves: List[Move]) -> List[Move]:
        self.rng.shuffle(moves)
        moves.sort(key=self._order_key, reverse=True)
        return moves

    def _negamax(self, board: Sequence[int], player: int, depth: int, alpha: float, beta: float) -> float:
        static = self.evaluate(board, player)
        if depth == 0 or abs(static) >= self.WIN_SCORE:
            # wcześniejsza wygrana jest lepsza od późniejszej
            return static + (depth if static >= self.WIN_SCORE else -depth if static <= -self.WIN_SCORE else 0)
        moves = legal_moves(board, player)
        if not moves:
            return static
        best = -math.inf
        for move in self._ordered(moves):
            value = -self._negamax(move.board, -player, depth - 1, -beta, -alpha)
            if value > best:
                best = value
            if best > alpha:
                alpha = best
            if alpha >= beta:
                break
        return best

    def search(self, state: GameState) -> Tuple[Move, float]:
        """Najlepszy ruch i jego ocena z perspektywy gracza na ruchu."""
        moves = self._ordered(state.legal_moves())
        if not moves:
            raise ValueError("Brak legalnych ruchów")
        alpha, beta = -math.inf, math.inf
        best_move, best_value = moves[0], -math.inf
        for move in moves:
            value = -self._negamax(move.board, -state.to_move, self.depth - 1, -beta, -alpha)
            if value > best_value:
                best_move, best_value = move, value
            alpha = max(alpha, best_value)
        return best_move, best_value

    def select_move(self, state: GameState) -> Move:
        return self.search(state)[0]
