from abalone_rl.engine import BLACK, WHITE, GameState
from abalone_rl.features import observation


def test_tactical_threats_match_capturing_moves():
    """Cecha [0] > 0 ⇔ przeciwnik ma ruch zbijający; [1] > 0 ⇔ agent ma ruch zbijający."""
    import random

    from abalone_rl.engine.board import legal_moves
    from abalone_rl.features import tactical_features

    rng = random.Random(0)
    checked = with_threat = 0
    for _ in range(15):
        state = GameState()
        while not state.is_terminal and state.ply < 250:
            for player in (BLACK, WHITE):
                tac = tactical_features(observation(state, player))[0]
                opp_can = any(m.captured for m in legal_moves(state.board, -player))
                own_can = any(m.captured for m in legal_moves(state.board, player))
                assert (tac[0] > 0) == opp_can and (tac[1] > 0) == own_can
                checked += 1
                with_threat += opp_can
            # przewaga ruchów zbijających, żeby partie dochodziły do zagrożeń
            moves = state.legal_moves()
            caps = [m for m in moves if m.captured]
            state = state.play(rng.choice(caps if caps and rng.random() < 0.7 else moves))
    assert with_threat > 50, (checked, with_threat)
