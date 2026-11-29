"""Plansza Abalone jako wektor 121 pól (siatka 11x11 ze ścianami).

Indeks pola: ``row * 11 + col``, gdzie ``row`` 1..9 odpowiada rzędom I..A
(I na górze), a ``col`` 1..9 to przekątne. Pola poza heksagonem mają wartość
``WALL``, więc wyjście poza planszę wykrywa się bez sprawdzania granic.
"""
from __future__ import annotations

from typing import Dict, List, NamedTuple, Optional, Sequence, Tuple

EMPTY = 0
BLACK = 1
WHITE = -1
WALL = 99

BOARD_SIZE = 121

# Kierunki ruchu jako stałe przesunięcia indeksu. Numeracja 1..6 jest zgodna
# z frontendem gry RAG-2 (pole ``direction`` w komunikatach).
DIRECTIONS: Dict[str, int] = {
    "NW": -11,
    "NE": -10,
    "E": 1,
    "SE": 11,
    "SW": 10,
    "W": -1,
}
DIRECTION_INDEX: Dict[int, int] = {offset: i for i, offset in enumerate(DIRECTIONS.values(), start=1)}
OFFSETS: Tuple[int, ...] = tuple(DIRECTIONS.values())
# Osie, wzdłuż których buduje się grupy (dodatnie przesunięcia).
AXES: Tuple[int, ...] = (1, 10, 11)

_ROWS = ("I", "H", "G", "F", "E", "D", "C", "B", "A")  # row 1..9
_VALID_COLS = {
    "A": range(1, 6),
    "B": range(1, 7),
    "C": range(1, 8),
    "D": range(1, 9),
    "E": range(1, 10),
    "F": range(2, 10),
    "G": range(3, 10),
    "H": range(4, 10),
    "I": range(5, 10),
}

STR_TO_IDX: Dict[str, int] = {}
IDX_TO_STR: Dict[int, str] = {}
for _row_num, _row_char in enumerate(_ROWS, start=1):
    for _col in _VALID_COLS[_row_char]:
        _idx = _row_num * 11 + _col
        STR_TO_IDX[f"{_row_char}{_col}"] = _idx
        IDX_TO_STR[_idx] = f"{_row_char}{_col}"

PLAYABLE: Tuple[int, ...] = tuple(sorted(IDX_TO_STR))
assert len(PLAYABLE) == 61

INITIAL_BLACK = ("A1", "A2", "A3", "A4", "A5", "B1", "B2", "B3", "B4", "B5", "B6", "C3", "C4", "C5")
INITIAL_WHITE = ("I5", "I6", "I7", "I8", "I9", "H4", "H5", "H6", "H7", "H8", "H9", "G5", "G6", "G7")


def to_index(coord: str) -> int:
    """'E5' -> 60. Rzuca ValueError dla pola spoza planszy."""
    try:
        return STR_TO_IDX[coord.upper()]
    except KeyError:
        raise ValueError(f"Nieistniejące pole: {coord}") from None


def to_string(index: int) -> str:
    """60 -> 'E5'. Rzuca ValueError dla ściany."""
    try:
        return IDX_TO_STR[index]
    except KeyError:
        raise ValueError(f"Indeks {index} nie jest polem planszy") from None


def empty_board() -> List[int]:
    board = [WALL] * BOARD_SIZE
    for idx in PLAYABLE:
        board[idx] = EMPTY
    return board


def initial_board() -> List[int]:
    board = empty_board()
    for coord in INITIAL_BLACK:
        board[to_index(coord)] = BLACK
    for coord in INITIAL_WHITE:
        board[to_index(coord)] = WHITE
    return board


def rotate180(board: Sequence[int]) -> List[int]:
    """Obrót planszy o 180°: pole i przechodzi na 120 - i (kolory bez zmian)."""
    return [board[BOARD_SIZE - 1 - i] for i in range(BOARD_SIZE)]


def rotate_index(index: int) -> int:
    return BOARD_SIZE - 1 - index


class Move(NamedTuple):
    """Legalny ruch wraz z jego skutkiem.

    ``marbles`` – posortowane rosnąco indeksy 1–3 kul grupy,
    ``direction`` – przesunięcie z ``OFFSETS``,
    ``captured`` – 1, jeśli ruch wypchnął kulę przeciwnika poza planszę,
    ``is_push`` – czy ruch jest sumito,
    ``board`` – plansza po ruchu (stan po akcji).
    """

    marbles: Tuple[int, ...]
    direction: int
    captured: int
    is_push: bool
    board: Tuple[int, ...]

    @property
    def direction_idx(self) -> int:
        return DIRECTION_INDEX[self.direction]


def _alignment(indices: Sequence[int]) -> Optional[int]:
    """Oś grupy (1, 10 lub 11), 0 dla jednej kuli, None gdy kule nie leżą w linii."""
    if len(indices) == 1:
        return 0
    diff = indices[1] - indices[0]
    if diff in AXES and (len(indices) == 2 or indices[2] - indices[1] == diff):
        return diff
    return None


def apply_move(
    board: Sequence[int], marbles: Sequence[int], direction: int, player: int
) -> Optional[Tuple[List[int], int, bool]]:
    """Wykonuje ruch grupy ``marbles`` (posortowanej rosnąco) w kierunku ``direction``.

    Zwraca ``(nowa_plansza, zbite_kule, czy_sumito)`` albo ``None`` dla ruchu
    nielegalnego.
    """
    if not 1 <= len(marbles) <= 3 or direction not in DIRECTION_INDEX:
        return None
    if any(board[i] != player for i in marbles):
        return None
    axis = _alignment(marbles)
    if axis is None:
        return None

    new_board = list(board)
    inline = len(marbles) == 1 or abs(direction) == axis

    if not inline:  # ruch boczny (broadside): wszystkie pola docelowe muszą być puste
        if any(board[i + direction] != EMPTY for i in marbles):
            return None
        for i in marbles:
            new_board[i] = EMPTY
        for i in marbles:
            new_board[i + direction] = player
        return new_board, 0, False

    # ruch liniowy (in-line), ewentualnie sumito
    front = marbles[-1] if direction > 0 else marbles[0]
    own = len(marbles)
    enemies: List[int] = []
    captured = 0
    cur = front + direction
    while True:
        piece = board[cur]
        if piece == player:
            return None  # własna kula za grupą lub za kulami przeciwnika
        if piece == -player:
            enemies.append(cur)
            if len(enemies) >= own:
                return None  # brak przewagi liczebnej
        elif piece == EMPTY:
            break
        else:  # WALL
            if not enemies:
                return None  # wypchnięcie własnej kuli
            captured = 1
            break
        cur += direction

    for i in reversed(enemies):
        target = i + direction
        if new_board[target] != WALL:
            new_board[target] = -player
    for i in marbles:
        new_board[i] = EMPTY
    for i in marbles:
        new_board[i + direction] = player
    return new_board, captured, bool(enemies)


def groups(board: Sequence[int], player: int) -> List[Tuple[int, ...]]:
    """Wszystkie grupy 1–3 kul gracza leżące w jednej linii (każda raz)."""
    result: List[Tuple[int, ...]] = []
    for start in PLAYABLE:
        if board[start] != player:
            continue
        result.append((start,))
        for axis in AXES:
            second = start + axis
            if board[second] != player:
                continue
            result.append((start, second))
            third = second + axis
            if board[third] == player:
                result.append((start, second, third))
    return result


def legal_moves(board: Sequence[int], player: int) -> List[Move]:
    moves: List[Move] = []
    for group in groups(board, player):
        for direction in OFFSETS:
            outcome = apply_move(board, group, direction, player)
            if outcome is not None:
                new_board, captured, is_push = outcome
                moves.append(Move(group, direction, captured, is_push, tuple(new_board)))
    return moves


def count(board: Sequence[int], player: int) -> int:
    return sum(1 for i in PLAYABLE if board[i] == player)


def render(board: Sequence[int]) -> str:
    """Plansza jako tekst (I na górze, A na dole); B = czarne, W = białe."""
    symbols = {BLACK: "B", WHITE: "W", EMPTY: "."}
    lines = []
    for row_char in _ROWS:
        cells = [symbols[board[to_index(f"{row_char}{c}")]] for c in _VALID_COLS[row_char]]
        lines.append(f"{row_char}: " + " " * (9 - len(cells)) + " ".join(cells))
    return "\n".join(lines)
