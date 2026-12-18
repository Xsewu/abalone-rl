import random

import pytest

from abalone_rl.engine import (
    BLACK,
    DIRECTIONS,
    EMPTY,
    MAX_PLIES,
    PLAYABLE,
    WALL,
    WHITE,
    GameState,
    apply_move,
    empty_board,
    initial_board,
    legal_moves,
    rotate180,
    rotate_index,
    to_index,
    to_string,
)

E, W, SE, SW, NE, NW = (DIRECTIONS[d] for d in ("E", "W", "SE", "SW", "NE", "NW"))


def board_with(black=(), white=()):
    board = empty_board()
    for c in black:
        board[to_index(c)] = BLACK
    for c in white:
        board[to_index(c)] = WHITE
    return board


def move(board, coords, direction, player=BLACK):
    return apply_move(board, sorted(to_index(c) for c in coords), direction, player)


def cells(board, player):
    return {to_string(i) for i in PLAYABLE if board[i] == player}


# --- plansza -----------------------------------------------------------------

def test_board_geometry():
    board = empty_board()
    assert len(board) == 121
    assert sum(1 for v in board if v == EMPTY) == 61
    assert sum(1 for v in board if v == WALL) == 60
    assert to_index("E5") == 60
    assert to_string(60) == "E5"
    with pytest.raises(ValueError):
        to_index("A6")
    with pytest.raises(ValueError):
        to_string(0)


def test_every_playable_cell_has_six_in_range_neighbours():
    for idx in PLAYABLE:
        for offset in DIRECTIONS.values():
            assert 0 <= idx + offset < 121


def test_initial_position():
    board = initial_board()
    assert len(cells(board, BLACK)) == 14
    assert len(cells(board, WHITE)) == 14


def test_opening_has_44_legal_moves_for_each_side():
    board = initial_board()
    assert len(legal_moves(board, BLACK)) == 44
    assert len(legal_moves(board, WHITE)) == 44


def test_rotation_maps_initial_position_onto_swapped_colours():
    board = initial_board()
    swapped = [-v if v in (BLACK, WHITE) else v for v in board]
    assert rotate180(board) == swapped
    assert rotate_index(to_index("E5")) == to_index("E5")


# --- ruchy -------------------------------------------------------------------

def test_single_marble_moves_to_empty_cell():
    new_board, captured, is_push = move(board_with(["E5"]), ["E5"], E)
    assert cells(new_board, BLACK) == {"E6"}
    assert (captured, is_push) == (0, False)


def test_single_marble_cannot_push():
    assert move(board_with(["E5"], ["E6"]), ["E5"], E) is None


def test_marble_cannot_push_itself_off_board():
    assert move(board_with(["E9"]), ["E9"], E) is None
    assert move(board_with(["E8", "E9"]), ["E8", "E9"], E) is None


@pytest.mark.parametrize(
    "own, enemy, expected_enemy",
    [
        (["E4", "E5"], ["E6"], {"E7"}),                       # 2:1
        (["E3", "E4", "E5"], ["E6"], {"E7"}),                 # 3:1
        (["E3", "E4", "E5"], ["E6", "E7"], {"E7", "E8"}),     # 3:2
    ],
)
def test_sumito_pushes(own, enemy, expected_enemy):
    new_board, captured, is_push = move(board_with(own, enemy), own, E)
    assert is_push and captured == 0
    assert cells(new_board, WHITE) == expected_enemy
    assert len(cells(new_board, BLACK)) == len(own)


@pytest.mark.parametrize(
    "own, enemy",
    [
        (["E4", "E5"], ["E6", "E7"]),               # 2:2
        (["E3", "E4", "E5"], ["E6", "E7", "E8"]),   # 3:3
    ],
)
def test_sumito_needs_numerical_superiority(own, enemy):
    assert move(board_with(own, enemy), own, E) is None


def test_sumito_blocked_by_own_marble_behind_enemy():
    board = board_with(["E4", "E5", "E7"], ["E6"])
    assert move(board, ["E4", "E5"], E) is None


def test_push_off_board_captures():
    board = board_with(["E7", "E8"], ["E9"])
    new_board, captured, is_push = move(board, ["E7", "E8"], E)
    assert (captured, is_push) == (1, True)
    assert cells(new_board, WHITE) == set()
    assert cells(new_board, BLACK) == {"E8", "E9"}


def test_three_two_push_captures_only_the_last_marble():
    board = board_with(["E4", "E5", "E6"], ["E7", "E8"])
    new_board, captured, _ = move(board, ["E4", "E5", "E6"], E)
    assert captured == 0  # E8 -> E9, nic nie spada
    board = board_with(["E5", "E6", "E7"], ["E8", "E9"])
    new_board, captured, _ = move(board, ["E5", "E6", "E7"], E)
    assert captured == 1
    assert cells(new_board, WHITE) == {"E9"}
    assert cells(new_board, BLACK) == {"E6", "E7", "E8"}


def test_push_in_negative_direction_uses_lowest_index_as_front():
    board = board_with(["E5", "E6"], ["E4"])
    new_board, captured, is_push = move(board, ["E5", "E6"], W)
    assert is_push and captured == 0
    assert cells(new_board, WHITE) == {"E3"}
    assert cells(new_board, BLACK) == {"E4", "E5"}


def test_broadside_moves_to_empty_cells():
    new_board, captured, is_push = move(board_with(["E4", "E5"]), ["E4", "E5"], SE)
    assert cells(new_board, BLACK) == {"D4", "D5"}
    assert (captured, is_push) == (0, False)


def test_broadside_cannot_push_or_leave_board():
    assert move(board_with(["E4", "E5"], ["D5"]), ["E4", "E5"], SE) is None
    assert move(board_with(["E4", "E5", "D4"]), ["E4", "E5"], SE) is None
    assert move(board_with(["A1", "A2"]), ["A1", "A2"], SE) is None


def test_groups_must_be_in_line_and_owned():
    assert move(board_with(["E4", "E6"]), ["E4", "E6"], E) is None
    assert move(board_with(["E4"], ["E5"]), ["E4", "E5"], E) is None
    assert move(board_with(["E1", "E2", "E3", "E4"]), ["E1", "E2", "E3", "E4"], E) is None


def test_inline_along_other_axes():
    # oś SE/NW (przesunięcie 11): E5 -> D5 -> C5
    board = board_with(["E5", "D5"], ["C5"])
    new_board, _, is_push = move(board, ["E5", "D5"], SE)
    assert is_push
    assert cells(new_board, WHITE) == {"B5"}
    # oś SW/NE (przesunięcie 10): E5 -> D4 -> C3
    board = board_with(["E5", "D4"], ["C3"])
    new_board, _, is_push = move(board, ["E5", "D4"], SW)
    assert is_push
    assert cells(new_board, WHITE) == {"B2"}


# --- symetria i losowe partie ----------------------------------------------------

def random_positions(n_games=20, seed=0):
    rng = random.Random(seed)
    for _ in range(n_games):
        state = GameState()
        for _ in range(rng.randint(0, 120)):
            moves = state.legal_moves()
            if not moves:
                break
            state = state.play(rng.choice(moves))
        yield state


def _move_set(board, player, transform=lambda i: i, flip=False):
    return {
        (tuple(sorted(transform(i) for i in m.marbles)), -m.direction if flip else m.direction)
        for m in legal_moves(board, player)
    }


def test_legal_moves_are_symmetric_under_rotation():
    for state in random_positions():
        for player in (BLACK, WHITE):
            original = _move_set(state.board, player, rotate_index, flip=True)
            rotated = _move_set(rotate180(state.board), player)
            assert original == rotated


def test_random_playouts_keep_marble_counts_consistent():
    for state in random_positions():
        lost = state.lost
        assert len(cells(state.board, BLACK)) == 14 - lost[BLACK]
        assert len(cells(state.board, WHITE)) == 14 - lost[WHITE]
        assert all(state.board[i] in (EMPTY, BLACK, WHITE) for i in PLAYABLE)
        assert all(state.board[i] == WALL for i in range(121) if i not in PLAYABLE)


# --- stan partii ---------------------------------------------------------------

def test_game_state_alternates_players_and_counts_plies():
    state = GameState()
    assert state.to_move == BLACK
    state = state.play(state.legal_moves()[0])
    assert (state.to_move, state.ply) == (WHITE, 1)


def test_capture_is_recorded_for_the_victim():
    board = tuple(board_with(["E7", "E8"], ["E9"]))
    state = GameState(board=board).play_marbles([to_index("E7"), to_index("E8")], E)
    assert state.lost == {BLACK: 0, WHITE: 1}


def test_sixth_capture_wins():
    board = tuple(board_with(["E7", "E8"], ["E9", "A1"]))
    state = GameState(board=board, captured=((BLACK, 0), (WHITE, 5)))
    state = state.play_marbles([to_index("E7"), to_index("E8")], E)
    assert state.winner == BLACK and state.is_terminal and not state.is_draw
    assert state.result_for(BLACK) == 1.0 and state.result_for(WHITE) == 0.0
    assert state.legal_moves() == []
    with pytest.raises(ValueError):
        state.play_marbles([to_index("E8"), to_index("E9")], W)


def test_draw_after_ply_limit():
    state = GameState(ply=MAX_PLIES - 1)
    state = state.play(state.legal_moves()[0])
    assert state.is_draw and state.is_terminal
    assert state.result_for(BLACK) == 0.5


def test_illegal_move_raises():
    with pytest.raises(ValueError):
        GameState().play_marbles([to_index("E5")], E)


def test_fast_legal_moves_match_apply_move():
    """Szybki generator = ``apply_move`` dla każdej grupy i kierunku (te same ruchy, ta sama kolejność)."""
    import random as _random

    from abalone_rl.engine.board import OFFSETS, apply_move, groups, legal_moves

    rng = _random.Random(1)
    checked = 0
    for _ in range(30):
        state = GameState()
        while not state.is_terminal:
            for player in (BLACK, WHITE):
                expected = []
                for group in groups(state.board, player):
                    for d in OFFSETS:
                        out = apply_move(state.board, group, d, player)
                        if out is not None:
                            expected.append((group, d, out[1], out[2], tuple(out[0])))
                assert [tuple(m) for m in legal_moves(state.board, player)] == expected
                checked += 1
            moves = state.legal_moves()
            # przewaga zbić, żeby trafiały się sumito i wypchnięcia
            pushes = [m for m in moves if m.is_push]
            state = state.play(rng.choice(pushes) if pushes and rng.random() < 0.5 else rng.choice(moves))
    assert checked > 1000


def test_threefold_repetition_is_a_draw():
    """Obie strony przestawiają kulę tam i z powrotem: trzecie wystąpienie pozycji kończy partię remisem."""
    state = GameState()

    def shuttle(s):
        # pojedyncza kula gracza na ruchu, którą da się przesunąć i cofnąć
        for m in s.legal_moves():
            if len(m.marbles) == 1 and not m.captured:
                back = (m.marbles[0] + m.direction,), -m.direction
                return m, back
        raise AssertionError

    (b, b_back), (w, w_back) = shuttle(state), shuttle(state.play(shuttle(state)[0]))
    plan = [b, w, b_back, w_back] * 2
    for i, move in enumerate(plan):
        assert not state.is_terminal
        state = state.play(move) if hasattr(move, "board") else state.play_marbles(*move)
    assert state.repetitions == 3 and state.is_terminal and state.is_draw
    assert state.result_for(BLACK) == 0.5 and state.ply == 8
