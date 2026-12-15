from collections import Counter

from abalone_rl.agents import AlphaBetaAgent, RandomAgent
from abalone_rl.agents.baselines import DISTANCE_FROM_CENTER
from abalone_rl.engine import BLACK, DIRECTIONS, WHITE, GameState, empty_board, to_index

E = DIRECTIONS["E"]


def state_with(black, white, to_move=BLACK, lost=(0, 0)):
    board = empty_board()
    for c in black:
        board[to_index(c)] = BLACK
    for c in white:
        board[to_index(c)] = WHITE
    return GameState(board=tuple(board), to_move=to_move, captured=((BLACK, lost[0]), (WHITE, lost[1])))


def test_center_rings_have_hexagonal_sizes():
    assert Counter(DISTANCE_FROM_CENTER.values()) == {0: 1, 1: 6, 2: 12, 3: 18, 4: 24}


def test_random_agent_plays_legal_moves():
    agent = RandomAgent(seed=0)
    state = GameState()
    for _ in range(30):
        move = agent.select_move(state)
        assert move in state.legal_moves()
        state = state.play(move)


def test_alphabeta_takes_winning_capture():
    # białe straciły już 5 kul; zepchnięcie E9 kończy partię
    state = state_with(["E7", "E8", "A1", "A2"], ["E9", "I5", "I6"], lost=(0, 5))
    for depth in (1, 2):
        move = AlphaBetaAgent(depth=depth, seed=0).select_move(state)
        assert move.captured == 1
        assert state.play(move).winner == BLACK


def test_alphabeta_depth2_avoids_losing_a_marble():
    # czarna kula na E8 jest zagrożona przez białe E6–E7 (sumito 2:1 na krawędź);
    # na głębokości 2 agent ucieka z zagrożonej linii albo broni się
    state = state_with(["E8", "A1", "A2", "A3"], ["E6", "E7", "I5", "I6", "I7"])
    agent = AlphaBetaAgent(depth=2, seed=0)
    move = agent.select_move(state)
    reply_captures = [m for m in state.play(move).legal_moves() if m.captured]
    assert not reply_captures


def test_alphabeta_is_seeded():
    state = GameState()
    a = AlphaBetaAgent(depth=1, seed=3).select_move(state)
    b = AlphaBetaAgent(depth=1, seed=3).select_move(state)
    assert a == b


def test_alphabeta_beats_random_agent():
    ab, rnd = AlphaBetaAgent(depth=1, seed=0), RandomAgent(seed=0)
    state = GameState()
    while not state.is_terminal:
        agent = ab if state.to_move == BLACK else rnd
        state = state.play(agent.select_move(state))
    assert state.lost[WHITE] > state.lost[BLACK]
