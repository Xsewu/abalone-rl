import numpy as np
import torch as th

from abalone_rl.agents.td_lambda import TDLambda
from abalone_rl.engine import BLACK, WHITE
from abalone_rl.env import AbaloneEnv
from evaluate import evaluate


def test_predict_returns_legal_action_for_both_colours():
    model = TDLambda(env=AbaloneEnv(), seed=0)
    for color in (BLACK, WHITE):
        env = AbaloneEnv(agent_color=color)
        obs, _ = env.reset(seed=1)
        action, _ = model.predict(obs, deterministic=True)
        assert env.action_masks()[int(action)]
        batch, _ = model.predict(np.stack([obs, obs]), deterministic=True)
        assert batch.shape == (2,) and batch[0] == action


def test_td_update_moves_value_towards_target():
    model = TDLambda(env=AbaloneEnv(), seed=0, learning_rate=0.01)
    obs = AbaloneEnv().reset(seed=0)[0]
    traces = [th.zeros_like(p) for p in model.policy.parameters()]
    before = float(model.policy(th.as_tensor(obs)))
    delta = model._td_update(obs, 1.0, 0.0, traces)
    after = float(model.policy(th.as_tensor(obs)))
    assert delta > 0 and after > before


def test_learn_save_load_round_trip(tmp_path):
    model = TDLambda(env=AbaloneEnv(opponent="random"), seed=0)
    model.learn(total_timesteps=60)
    assert model.num_timesteps >= 60
    path = tmp_path / "td.zip"
    model.save(path)
    loaded = TDLambda.load(path)
    assert loaded.lambda_ == 0.7 and loaded.hidden_size == 128
    obs = AbaloneEnv().reset(seed=2)[0]
    a1, _ = model.predict(obs, deterministic=True)
    a2, _ = loaded.predict(obs, deterministic=True)
    assert a1 == a2


def test_evaluate_reports_score():
    model = TDLambda(env=AbaloneEnv(), seed=0)
    r = evaluate(model, "random", games=2)
    assert 0.0 <= r["score"] <= 1.0 and 0.0 <= r["draw_rate"] <= 1.0


def test_saved_model_plays_as_opponent(tmp_path):
    from abalone_rl.engine import GameState
    from abalone_rl.env import AbaloneEnv

    model = TDLambda("MlpPolicy", AbaloneEnv(), seed=0)
    path = tmp_path / "frozen.zip"
    model.save(path)
    state = GameState()
    move = model.select_move(state)
    assert move in state.legal_moves()

    env = AbaloneEnv(opponent=f"model:{path}", agent_color=BLACK)
    env.reset(seed=0)
    for _ in range(5):
        env.step(int(np.flatnonzero(env.action_masks())[0]))
    assert env.state.ply == 10


def test_search_depth_two_picks_legal_moves():
    from abalone_rl.engine import GameState

    model = TDLambda("MlpPolicy", AbaloneEnv(), seed=0)
    model.search_depth = 2
    state = GameState()
    for _ in range(6):
        move = model.select_move(state)
        assert move in state.legal_moves()
        state = state.play(move)
    obs = AbaloneEnv().reset(seed=1)[0]
    action, _ = model.predict(obs, deterministic=True)
    assert 0 <= int(action) < 1734


def test_self_play_uses_current_model_as_opponent():
    model = TDLambda("MlpPolicy", AbaloneEnv(), seed=0, self_play=True)
    model.learn(30)
    assert model.env.envs[0].unwrapped.opponent is model


def test_takes_winning_move_even_when_value_is_inflated():
    from abalone_rl.engine.board import empty_board, to_index
    from abalone_rl.engine.game import GameState
    model = TDLambda(env=AbaloneEnv(), seed=0)
    with th.no_grad():
        model.policy.net[2].bias.fill_(100.0)  # V nieterminalnych stanów maksymalnie zawyżone
    board = empty_board()
    for c in ("A2", "A3", "E5"):
        board[to_index(c)] = BLACK
    for c in ("A1", "I9"):
        board[to_index(c)] = WHITE
    # białe straciły 5 kul; A3-A2 spycha A1 za planszę
    state = GameState(board=tuple(board), to_move=BLACK, captured=((BLACK, 0), (WHITE, 5)))
    assert any(state.play(m).winner == BLACK for m in state.legal_moves())
    assert state.play(model.select_move(state)).winner == BLACK


def test_multi_layer_value_net_saves_and_loads(tmp_path):
    model = TDLambda(env=AbaloneEnv(), seed=0, hidden_size=[32, 16])
    assert sum(isinstance(m, th.nn.Linear) for m in model.policy.net) == 3
    obs = AbaloneEnv().reset(seed=0)[0]
    model.save(tmp_path / "m.zip")
    loaded = TDLambda.load(tmp_path / "m.zip")
    assert loaded.predict(obs, deterministic=True)[0] == model.predict(obs, deterministic=True)[0]


def test_value_scale_keeps_winning_move_guarantee():
    import pytest
    model = TDLambda(env=AbaloneEnv(), seed=0, capture_reward=0.5, value_scale=1.45, beta=0.0)
    assert model.policy.scale == 1.45
    with pytest.raises(ValueError):
        TDLambda(env=AbaloneEnv(), seed=0, capture_reward=0.1, value_scale=1.2)


def test_tactical_inputs_learn_save_load(tmp_path):
    model = TDLambda(env=AbaloneEnv(opponent="random"), seed=0, tactical=True, hidden_size=16)
    assert model.policy.net[0].in_features == 125 + 8
    model.learn(total_timesteps=40)
    model.save(tmp_path / "td.zip")
    loaded = TDLambda.load(tmp_path / "td.zip")
    obs = AbaloneEnv().reset(seed=2)[0]
    assert model.predict(obs, deterministic=True)[0] == loaded.predict(obs, deterministic=True)[0]


def test_learning_rate_decays_linearly_and_model_saves(tmp_path):
    model = TDLambda(env=AbaloneEnv(opponent="random"), seed=0, learning_rate=1e-3, final_learning_rate=1e-4)
    assert np.isclose(model.lr_schedule(1.0), 1e-3) and np.isclose(model.lr_schedule(0.0), 1e-4)
    model.learn(total_timesteps=20)
    model.save(tmp_path / "td.zip")
    assert np.isclose(TDLambda.load(tmp_path / "td.zip").lr_schedule(0.0), 1e-4)


def test_conv_kernel_covers_exactly_hex_neighbours():
    from abalone_rl.agents.td_lambda import ConvValueNet
    from abalone_rl.engine.board import OFFSETS, to_index

    net = ConvValueNet(n_inputs=125)
    centre = to_index("E5")
    x = th.zeros(1, 3, 121)
    x[0, 0, centre] = 1.0
    w = net.convs[0].weight * net.mask
    out = th.nn.functional.conv2d(x.view(1, 3, 11, 11), w, None, padding=1).abs().sum(1).flatten()
    assert set(th.nonzero(out).flatten().tolist()) == {centre, *(centre + d for d in OFFSETS)}


def test_conv_net_learns_saves_and_loads(tmp_path):
    model = TDLambda(env=AbaloneEnv(opponent="random"), seed=0, net="conv", hidden_size=16, tactical=True)
    model.learn(total_timesteps=30)
    model.save(tmp_path / "td.zip")
    loaded = TDLambda.load(tmp_path / "td.zip")
    obs = AbaloneEnv().reset(seed=2)[0]
    assert model.predict(obs, deterministic=True)[0] == loaded.predict(obs, deterministic=True)[0]
