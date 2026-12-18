"""Stan partii: plansza, gracz na ruchu, zbite kule, licznik półruchów."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from .board import BLACK, WHITE, Move, apply_move, initial_board, legal_moves

WIN_CAPTURES = 6
MAX_PLIES = 300
REPETITION_DRAW = 3  # trzecie wystąpienie tej samej pozycji (plansza + gracz na ruchu) = remis


@dataclass(frozen=True)
class GameState:
    """Niemutowalny stan partii.

    ``captured[p]`` to liczba kul gracza ``p`` wypchniętych z planszy.
    Remis następuje po ``MAX_PLIES`` półruchach bez rozstrzygnięcia albo gdy ta sama pozycja
    wystąpi ``REPETITION_DRAW`` razy. ``history`` to skróty wcześniejszych pozycji partii.
    """

    board: Tuple[int, ...] = field(default_factory=lambda: tuple(initial_board()))
    to_move: int = BLACK
    captured: Tuple[Tuple[int, int], ...] = ((BLACK, 0), (WHITE, 0))
    ply: int = 0
    history: Tuple[int, ...] = field(default=(), repr=False, compare=False)

    @property
    def lost(self) -> Dict[int, int]:
        return dict(self.captured)

    def legal_moves(self) -> List[Move]:
        if self.is_terminal:
            return []
        return legal_moves(self.board, self.to_move)

    def play(self, move: Move) -> "GameState":
        """Zwraca stan po ruchu. ``move`` musi pochodzić z ``legal_moves()``."""
        if self.is_terminal:
            raise ValueError("Partia jest zakończona")
        lost = self.lost
        opponent = -self.to_move
        lost[opponent] += move.captured
        return GameState(
            board=move.board,
            to_move=opponent,
            captured=((BLACK, lost[BLACK]), (WHITE, lost[WHITE])),
            ply=self.ply + 1,
            history=self.history + (self._key,),
        )

    def play_marbles(self, marbles, direction: int) -> "GameState":
        """Ruch podany jako indeksy kul i przesunięcie; ValueError, gdy nielegalny."""
        marbles = tuple(sorted(marbles))
        outcome = apply_move(self.board, marbles, direction, self.to_move)
        if outcome is None or self.is_terminal:
            raise ValueError(f"Nielegalny ruch: {marbles} -> {direction}")
        new_board, captured, is_push = outcome
        return self.play(Move(marbles, direction, captured, is_push, tuple(new_board)))

    @property
    def winner(self) -> Optional[int]:
        """BLACK/WHITE dla wygranej, None dla trwającej partii lub remisu."""
        lost = self.lost
        if lost[WHITE] >= WIN_CAPTURES:
            return BLACK
        if lost[BLACK] >= WIN_CAPTURES:
            return WHITE
        return None

    @property
    def _key(self) -> int:
        return hash((self.board, self.to_move))

    @property
    def repetitions(self) -> int:
        """Ile razy bieżąca pozycja wystąpiła w partii (łącznie z bieżącym)."""
        return self.history.count(self._key) + 1 if self.history else 1

    @property
    def is_draw(self) -> bool:
        return self.winner is None and (self.ply >= MAX_PLIES or self.repetitions >= REPETITION_DRAW)

    @property
    def is_terminal(self) -> bool:
        return self.winner is not None or self.ply >= MAX_PLIES or self.repetitions >= REPETITION_DRAW

    def result_for(self, player: int) -> float:
        """Wynik w punktach z perspektywy gracza: 1 / 0,5 / 0 (tylko dla stanu końcowego)."""
        if not self.is_terminal:
            raise ValueError("Partia trwa")
        if self.winner is None:
            return 0.5
        return 1.0 if self.winner == player else 0.0
