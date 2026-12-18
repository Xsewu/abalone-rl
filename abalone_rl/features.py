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


_CENTER_IDX = np.array(CENTER_CELLS)
_TRI_IDX = np.array(TRIANGLES)
_LINE_IDX = np.array(LINES)
_PLAYABLE_IDX = np.array(PLAYABLE)


def potentials(boards: np.ndarray, player: int) -> np.ndarray:
    """``potential`` dla wielu plansz naraz; ``boards`` ma kształt (N, 121)."""
    out = np.zeros(len(boards))
    for p, sign in ((player, 1.0), (-player, -1.0)):
        own = boards == p
        c = own[:, _CENTER_IDX].sum(1) / C_MAX
        t = own[:, _TRI_IDX].all(2).sum(1) / T_MAX
        l = own[:, _LINE_IDX].all(2).sum(1) / L_MAX
        out += sign * (W_CENTER * c + W_TRIANGLES * t + W_LINES * l)
    return out


def observations(boards: np.ndarray, player: int, lost_own: np.ndarray, lost_opp: np.ndarray, ply: np.ndarray) -> np.ndarray:
    """``observation`` dla wielu stanów naraz (plansze (N, 121) w układzie silnika)."""
    canon = boards if player == BLACK else boards[:, ::-1]  # rotate180: i -> 120 - i
    cells = canon[:, _PLAYABLE_IDX]
    obs = np.empty((len(boards), OBS_SIZE), dtype=np.float32)
    obs[:, :61] = cells == player
    obs[:, 61:122] = cells == -player
    obs[:, 122] = lost_own / WIN_CAPTURES
    obs[:, 123] = lost_opp / WIN_CAPTURES
    obs[:, 124] = ply / MAX_PLIES
    return obs


def observation(state: GameState, player: int) -> np.ndarray:
    """125 cech z perspektywy ``player`` (niezależnie od tego, kto ma ruch).

    [0:61] plansza własna {0,1}, [61:122] plansza przeciwnika {0,1},
    [122] utracone kule własne / 6, [123] utracone kule przeciwnika / 6,
    [124] numer półruchu / MAX_PLIES (300).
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


# --- cechy taktyczne (wariant eksperymentalny spoza raportu, hiperparametr ``tactical``) ---------
# Liczone z obserwacji (układ kanoniczny: +1 kule agenta, −1 przeciwnika), więc działają też w predict.
TACTICAL_SIZE = 8


def _capture_patterns() -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Wzorce zbicia w jednym ruchu: k kul atakujących, za nimi m < k broniących, za nimi ściana.

    Zwraca indeksy pól (P, 6), oczekiwane wartości z perspektywy obrońcy (+1 broniący, −1 atakujący,
    99 ściana, 0 = dowolne) i numer grupy (pole ostatniej kuli broniącej, kierunek) do zliczania bez powtórzeń.
    """
    from .engine.board import OFFSETS, WALL

    idx, val, grp = [], [], []
    for t in PLAYABLE:
        for g, d in enumerate(OFFSETS):
            if t + d in _PLAYABLE_SET:
                continue  # za broniącymi musi być ściana
            for k, m in ((2, 1), (3, 1), (3, 2)):
                cells = [t + d] + [t - j * d for j in range(m)] + [t - (m + j) * d for j in range(k)]
                if any(c not in _PLAYABLE_SET for c in cells[1:]):
                    continue
                vals = [WALL] + [1] * m + [-1] * k
                pad = 6 - len(cells)
                idx.append(cells + [0] * pad)
                val.append(vals + [0] * pad)
                grp.append(t * 6 + g)
    return np.array(idx), np.array(val), np.array(grp)


_CAP_IDX, _CAP_VAL, _CAP_GRP = _capture_patterns()
_CAP_STARTS = np.flatnonzero(np.r_[True, np.diff(_CAP_GRP) != 0])  # wzorce jednej grupy leżą obok siebie
_EDGE_IDX = np.array([i for i in PLAYABLE if any(i + d not in _PLAYABLE_SET for d in (1, -1, 10, -10, 11, -11))])
_DIST = np.array([_hex_distance(i, CENTER) for i in PLAYABLE], dtype=np.float32)
_PAIRS = np.array([(_SLOT[i], _SLOT[i + d]) for i in PLAYABLE for d in AXES if i + d in _PLAYABLE_SET])


def _threats(boards: np.ndarray) -> np.ndarray:
    """Liczba różnych (kula, kierunek), w których przeciwnik (−1) może zbić kulę gracza (+1) jednym ruchem."""
    cells = boards[:, _CAP_IDX]  # (N, P, 6)
    hit = ((cells == _CAP_VAL) | (_CAP_VAL == 0)).all(2)  # (N, P)
    return np.maximum.reduceat(hit, _CAP_STARTS, axis=1).sum(1)


def tactical_features(obs: np.ndarray) -> np.ndarray:
    """8 cech taktycznych dla obserwacji (N, 125) z perspektywy agenta:

    [0] kule agenta do zbicia przez przeciwnika jednym ruchem / 6, [1] to samo dla przeciwnika / 6,
    [2–3] kule agenta / przeciwnika na krawędzi / 14, [4–5] średnia odległość od środka / 4,
    [6–7] pary sąsiadujących kul agenta / przeciwnika / 30.
    """
    obs = np.asarray(obs, dtype=np.float32).reshape(-1, OBS_SIZE)
    own, opp = obs[:, :61], obs[:, 61:122]
    boards = np.full((len(obs), 121), 99, dtype=np.int8)
    boards[:, _PLAYABLE_IDX] = (own - opp).astype(np.int8)
    out = np.empty((len(obs), TACTICAL_SIZE), dtype=np.float32)
    out[:, 0] = _threats(boards) / 6
    out[:, 1] = _threats(-np.where(boards == 99, -99, boards)) / 6
    slot_edge = np.array([_SLOT[i] for i in _EDGE_IDX])
    for j, plane in enumerate((own, opp)):
        out[:, 2 + j] = plane[:, slot_edge].sum(1) / 14
        out[:, 4 + j] = (plane @ _DIST) / np.maximum(plane.sum(1), 1) / 4
        out[:, 6 + j] = (plane[:, _PAIRS[:, 0]] * plane[:, _PAIRS[:, 1]]).sum(1) / 30
    return out
