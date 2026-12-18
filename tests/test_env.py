import random

import gymnasium as gym
import numpy as np
import pytest

from abalone_rl.engine import BLACK, MAX_PLIES, WHITE, GameState, empty_board, rotate180, to_index
from abalone_rl.env import ACTIONS, ENV_ID, N_ACTIONS, AbaloneEnv, decode, encode
from abalone_rl.features import (
    CENTER_CELLS,
    LINES,
    OBS_SIZE,
    TRIANGLES,
    count_lines,
    count_triangles,
    decode_observation,
    observation,
    potential,
)


def random_states(n=15, seed=0):
    rng = random.Random(seed)
    for _ in range(n):
        state = GameState()
        for _ in range(rng.randint(0, 100)):
            if state.is_terminal:
                break
            state = state.play(rng.choice(state.legal_moves()))
        yield state


# --- cechy -------------------------------------------------------------------

def test_pattern_counts():
    assert len(CENTER_CELLS) == 19
    assert len(set(TRIANGLES)) == len(TRIANGLES)
    assert len(set(LINES)) == len(LINES)


def test_triangle_and_line_counting():
    board = empty_board()
    for c in ("E4", "E5", "D4"):  # E4-E5 (oś E), E4-D4 (oś SE), E5-D4 (oś SW)
        board[to_index(c)] = BLACK
    assert count_triangles(board, BLACK) == 1
    board = empty_board()
    for c in ("E3", "E4", "E5", "E6"):
        board[to_index(c)] = BLACK
    assert count_lines(board, BLACK) == 2
    assert count_triangles(board, BLACK) == 0


def test_observation_is_symmetric_for_both_colours_at_start():
    state = GameState()
    black, white = observation(state, BLACK), observation(state, WHITE)
    assert black.shape == (OBS_SIZE,) and black.dtype == np.float32
    assert black[:61].sum() == 14 and black[61:122].sum() == 14
    np.testing.assert_array_equal(black, white)


def test_observation_round_trip():
    for state in random_states():
        for player in (BLACK, WHITE):
            board, lost_own, lost_opp, ply = decode_observation(observation(state, player))
            expected = list(state.board) if player == BLACK else rotate180(state.board)
            expected = [(BLACK if v == player else WHITE if v == -player else v) for v in expected]
            assert board == expected
            assert (lost_own, lost_opp, ply) == (state.lost[player], state.lost[-player], state.ply)


def test_potential_is_antisymmetric_and_bounded():
    assert potential(GameState().board, BLACK) == pytest.approx(0.0)
    for state in random_states():
        p = potential(state.board, BLACK)
        assert -1.0 <= p <= 1.0
        assert p == pytest.approx(-potential(state.board, WHITE))


# --- akcje -------------------------------------------------------------------

def test_action_space_size_and_uniqueness():
    assert N_ACTIONS == 1734
    assert len(set(ACTIONS)) == N_ACTIONS


def test_every_legal_move_round_trips_through_action_index():
    for state in random_states():
        for move in state.legal_moves():
            idx = encode(move.marbles, move.direction, state.to_move)
            assert decode(idx, state.to_move) == (move.marbles, move.direction)


def test_same_opening_move_has_same_index_for_both_colours():
    state = GameState()
    black = {encode(m.marbles, m.direction, BLACK) for m in state.legal_moves()}
    white_state = GameState(to_move=WHITE)
    white = {encode(m.marbles, m.direction, WHITE) for m in white_state.legal_moves()}
    assert black == white


# --- środowisko ---------------------------------------------------------------

def play_random_episode(env, seed=0):
    rng = np.random.default_rng(seed)
    obs, info = env.reset(seed=seed)
    total, steps = 0.0, 0
    terminated = False
    while not terminated:
        mask = env.action_masks()
        assert mask.any()
        action = int(rng.choice(np.flatnonzero(mask)))
        obs, reward, terminated, truncated, info = env.step(action)
        assert not truncated
        assert env.observation_space.contains(obs)
        total += reward
        steps += 1
    return total, steps, info


def test_gym_make_registered_env():
    env = gym.make(ENV_ID)
    obs, info = env.reset(seed=1)
    assert obs.shape == (OBS_SIZE,)
    assert env.unwrapped.action_masks().sum() == 44 or info["agent_color"] == WHITE


def test_white_agent_waits_for_opponent_first_move():
    env = AbaloneEnv(agent_color=WHITE)
    obs, info = env.reset(seed=0)
    assert info["ply"] == 1 and env.state.to_move == WHITE


def test_full_random_episode_ends_with_result():
    env = AbaloneEnv(opponent="random")
    total, steps, info = play_random_episode(env, seed=3)
    assert info["result"] in (0.0, 0.5, 1.0)
    assert info["ply"] <= MAX_PLIES
    with pytest.raises(RuntimeError):
        env.step(0)


def test_illegal_action_raises():
    env = AbaloneEnv()
    env.reset(seed=0)
    illegal = int(np.flatnonzero(~env.action_masks())[0])
    with pytest.raises(ValueError):
        env.step(illegal)


def test_legal_afterstates_match_mask_and_engine():
    env = AbaloneEnv(agent_color=BLACK)
    env.reset(seed=0)
    after = env.legal_afterstates()
    assert {a.action for a in after} == set(np.flatnonzero(env.action_masks()))
    first = after[0]
    marbles, direction = decode(first.action, BLACK)
    expected = env.state.play_marbles(marbles, direction)
    np.testing.assert_array_equal(first.observation, observation(expected, BLACK))


def test_winning_move_rewards_agent():
    board = empty_board()
    for c in ("E7", "E8", "A1"):
        board[to_index(c)] = BLACK
    for c in ("E9", "I5", "I6"):
        board[to_index(c)] = WHITE
    state = GameState(board=tuple(board), captured=((BLACK, 0), (WHITE, 5)))
    env = AbaloneEnv(agent_color=BLACK, beta=0.0)
    env.reset(options={"state": state})
    win = encode((to_index("E7"), to_index("E8")), 1, BLACK)
    assert [a for a in env.legal_afterstates() if a.action == win][0].reward == pytest.approx(1.1)
    _, reward, terminated, _, info = env.step(win)
    assert terminated and info["result"] == 1.0
    assert reward == pytest.approx(1.1)  # +1 za wygraną, +0,1 za kulę


def test_set_opponent_switches_to_alphabeta():
    env = AbaloneEnv(opponent="random")
    env.set_opponent("alphabeta1")
    env.reset(seed=0)
    assert type(env.opponent).__name__ == "AlphaBetaAgent"


def test_pool_starts_follow_schedule(tmp_path):
    from abalone_rl.engine.game import WIN_CAPTURES

    # mała pula: jedna "końcówka" (3:3 kule) i jedna pozycja środka partii
    end = GameState(captured=((BLACK, 3), (WHITE, 3)), ply=100)
    mid = GameState(ply=30)
    rows = {}
    for k, s in (("end", end), ("mid", mid)):
        rows[f"{k}_board"] = np.array([s.board], dtype=np.int8)
        for f, v in (("to_move", s.to_move), ("lost_black", s.lost[BLACK]), ("lost_white", s.lost[WHITE]), ("ply", s.ply)):
            rows[f"{k}_{f}"] = np.array([v], dtype=np.int16)
    path = tmp_path / "pool.npz"
    np.savez(path, **rows)

    env = AbaloneEnv(positions=str(path), agent_color=BLACK)
    assert env.start_probs() == pytest.approx((0.6, 0.3, 0.1))
    env.progress = 1.0
    assert env.start_probs() == pytest.approx((0.1, 0.3, 0.6))

    env.progress = 0.0
    env.reset(seed=0)
    kinds = []
    for _ in range(300):
        env.reset()
        assert not env.state.is_terminal and env.state.lost[WHITE] < WIN_CAPTURES
        kinds.append("end" if env.state.ply == 100 else "mid" if env.state.ply == 30 else "start")
    assert 0.5 < kinds.count("end") / 300 < 0.7
    assert kinds.count("start") > 0
    # jawnie podany stan ma pierwszeństwo przed pulą
    env.reset(options={"state": GameState()})
    assert env.state.ply == 0


def test_vectorized_afterstates_match_scalar_features():
    from abalone_rl.env import afterstates
    from abalone_rl.features import observation, potential

    rng = random.Random(5)
    state = GameState()
    for _ in range(150):
        if state.is_terminal:
            state = GameState()
        player = state.to_move
        for cand, move in zip(afterstates(state, player, 0.1, 0.0), state.legal_moves()):
            after = state.play(move)
            np.testing.assert_array_equal(cand.observation, observation(after, player))
            if not cand.terminal:
                assert cand.potential == pytest.approx(potential(after.board, player))
        moves = state.legal_moves()
        pushes = [m for m in moves if m.is_push]
        state = state.play(rng.choice(pushes) if pushes and rng.random() < 0.5 else rng.choice(moves))
