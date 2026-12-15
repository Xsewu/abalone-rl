"""Obserwacja agenta (125 cech) i potencjał formacji Φ (raport, sekcje 3.2 i 3.4)."""
from __future__ import annotations

from typing import List, Sequence, Tuple

import numpy as np

from .engine.board import AXES, BLACK, PLAYABLE, WHITE, rotate180
from .engine.game import MAX_PLIES, WIN_CAPTURES, GameState

OBS_SIZE = 61 + 61 + 3
_SLOT = {idx: k for k, idx in enumerate(PLAYABLE)}
_PLAYABLE_SET = frozenset(PLAYABLE)


def _hex_distance(a: int, b: int) -> int:
    ra, ca = divmod(a, 11)
    rb, cb = divmod(b, 11)
    dr, dc = ra - rb, ca - cb
    return max(abs(dr), abs(dc), abs(dr + dc))


CENTER = 60  # E5
CENTER_RADIUS = 2
CENTER_CELLS: Tuple[int, ...] = tuple(i for i in PLAYABLE if _hex_distance(i, CENTER) <= CENTER_RADIUS)

# Trójkąty trzech wzajemnie stykających się pól (każdy raz, kotwica = najmniejszy indeks).
TRIANGLES: Tuple[Tuple[int, int, int], ...] = tuple(
    tri
    for i in PLAYABLE
    for tri in ((i, i + 1, i + 11), (i, i + 10, i + 11))
    if all(j in _PLAYABLE_SET for j in tri)
)

# Szeregi trzech kolejnych pól wzdłuż osi; szereg 4 kul zawiera dwa takie szeregi.
LINES: Tuple[Tuple[int, int, int], ...] = tuple(
    (i, i + a, i + 2 * a)
    for i in PLAYABLE
    for a in AXES
    if i + a in _PLAYABLE_SET and i + 2 * a in _PLAYABLE_SET
)

# Największe wartości składników dla 14 kul jednego gracza (wyznaczone numerycznie,
# skrypt: experiments/formation_maxima.py).
C_MAX = 14
T_MAX = 16  # = floor(2n + 1 - sqrt(12n - 3)) dla n = 14 (maksimum na siatce trójkątnej)
L_MAX = 16

W_CENTER, W_TRIANGLES, W_LINES = 0.4, 0.4, 0.2


def canonical_board(board: Sequence[int], player: int) -> List[int]:
    """Plansza w układzie gracza: dla białych obrócona o 180°, by jego kule zaczynały na dole."""
    return list(board) if player == BLACK else rotate180(board)


def count_center(board: Sequence[int], player: int) -> int:
    return sum(1 for i in CENTER_CELLS if board[i] == player)


def count_triangles(board: Sequence[int], player: int) -> int:
    return sum(1 for a, b, c in TRIANGLES if board[a] == player and board[b] == player and board[c] == player)


def count_lines(board: Sequence[int], player: int) -> int:
    return sum(1 for a, b, c in LINES if board[a] == player and board[b] == player and board[c] == player)


def potential(board: Sequence[int], player: int) -> float:
    """Φ(s) ∈ [-1, 1] z perspektywy ``player`` (różnice agent − przeciwnik, znormalizowane)."""
    opp = -player
    c = (count_center(board, player) - count_center(board, opp)) / C_MAX
    t = (count_triangles(board, player) - count_triangles(board, opp)) / T_MAX
    l = (count_lines(board, player) - count_lines(board, opp)) / L_MAX
    return W_CENTER * c + W_TRIANGLES * t + W_LINES * l


def observation(state: GameState, player: int) -> np.ndarray:
    """125 cech z perspektywy ``player`` (niezależnie od tego, kto ma ruch).

    [0:61] plansza własna {0,1}, [61:122] plansza przeciwnika {0,1},
    [122] utracone kule własne / 6, [123] utracone kule przeciwnika / 6,
    [124] numer półruchu / 200.
    """
    board = canonical_board(state.board, player)
    obs = np.zeros(OBS_SIZE, dtype=np.float32)
    for k, idx in enumerate(PLAYABLE):
        piece = board[idx]
        if piece == player:
            obs[k] = 1.0
        elif piece == -player:
            obs[61 + k] = 1.0
    lost = state.lost
    obs[122] = lost[player] / WIN_CAPTURES
    obs[123] = lost[-player] / WIN_CAPTURES
    obs[124] = state.ply / MAX_PLIES
    return obs


def decode_observation(obs: np.ndarray) -> Tuple[List[int], int, int, int]:
    """Odwrotność ``observation``: plansza w układzie kanonicznym, gdzie gracz = BLACK.

    Zwraca ``(plansza, utracone_własne, utracone_przeciwnika, półruch)``.
    """
    from .engine.board import empty_board

    obs = np.asarray(obs).reshape(-1)
    board = empty_board()
    for k, idx in enumerate(PLAYABLE):
        if obs[k] > 0.5:
            board[idx] = BLACK
        elif obs[61 + k] > 0.5:
            board[idx] = WHITE
    return (
        board,
        int(round(float(obs[122]) * WIN_CAPTURES)),
        int(round(float(obs[123]) * WIN_CAPTURES)),
        int(round(float(obs[124]) * MAX_PLIES)),
    )
