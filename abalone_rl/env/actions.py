"""Stała przestrzeń akcji: każda para (grupa 1–3 pól w linii, kierunek), w której
wszystkie pola grupy i pola docelowe leżą na planszy.

Akcje są zapisane w układzie kanonicznym agenta (dla białych plansza obrócona
o 180°), więc ta sama sieć/polityka obsługuje oba kolory.
"""
from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from ..engine.board import AXES, BLACK, OFFSETS, PLAYABLE, rotate_index

Action = Tuple[Tuple[int, ...], int]

_PLAYABLE_SET = frozenset(PLAYABLE)


def _all_groups() -> List[Tuple[int, ...]]:
    groups = [(i,) for i in PLAYABLE]
    for i in PLAYABLE:
        for a in AXES:
            if i + a in _PLAYABLE_SET:
                groups.append((i, i + a))
                if i + 2 * a in _PLAYABLE_SET:
                    groups.append((i, i + a, i + 2 * a))
    return groups


ACTIONS: Tuple[Action, ...] = tuple(
    (group, d)
    for group in _all_groups()
    for d in OFFSETS
    if all(i + d in _PLAYABLE_SET for i in group)
)
ACTION_INDEX: Dict[Action, int] = {a: k for k, a in enumerate(ACTIONS)}
N_ACTIONS = len(ACTIONS)


def to_canonical(marbles: Sequence[int], direction: int, player: int) -> Action:
    """Ruch w układzie bezwzględnym -> akcja w układzie gracza."""
    if player == BLACK:
        return tuple(sorted(marbles)), direction
    return tuple(sorted(rotate_index(i) for i in marbles)), -direction


def from_canonical(action: Action, player: int) -> Action:
    """Akcja w układzie gracza -> ruch w układzie bezwzględnym (obrót jest inwolucją)."""
    return to_canonical(action[0], action[1], player)


def encode(marbles: Sequence[int], direction: int, player: int) -> int:
    return ACTION_INDEX[to_canonical(marbles, direction, player)]


def decode(index: int, player: int) -> Action:
    return from_canonical(ACTIONS[index], player)
