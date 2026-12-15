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
