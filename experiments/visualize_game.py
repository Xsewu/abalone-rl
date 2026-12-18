"""Interaktywna wizualizacja jednej rozstrzygniętej partii: plansza i składniki nagrody TD(λ) krok po kroku.

Model gra zachłannie wzorem (2) od pozycji standardowej (4 losowe półruchy otwierające, jak w ocenie).
Szuka pierwszej partii zakończonej wygraną lub porażką (nie remisem), potem otwiera okno:
suwak / strzałki ←→ / Home / End / kliknięcie w wykres zmieniają krok agenta.

Nagroda jest rozłożona tak jak w uczeniu (przejście między stanami po akcji s'_t → s'_{t+1}):
    r = r_op(t) + r_ag(t+1) + β(γΦ(s'_{t+1}) − Φ(s'_t)),   δ = r + γV(s'_{t+1}) − V(s'_t),
r_op – skutek odpowiedzi przeciwnika, r_ag – skutek kolejnego ruchu agenta; V = Φ = 0 w stanie końcowym.

    .venv/Scripts/python.exe experiments/visualize_game.py trained-agents/TDLambda/Abalone-Pool-v0_10/Abalone-Pool-v0.zip
    ... --opponent random --seed 3 --color white
"""
import argparse
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from abalone_rl.agents.td_lambda import TDLambda  # noqa: E402
from abalone_rl.engine.board import BLACK, DIRECTIONS, PLAYABLE, WHITE, to_string  # noqa: E402
from abalone_rl.engine.game import GameState  # noqa: E402
from abalone_rl.env.abalone_env import afterstates, make_opponent, terminal_reward  # noqa: E402

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
DIR_NAME = {v: k for k, v in DIRECTIONS.items()}


def move_name(move) -> str:
    return "-".join(to_string(i) for i in move.marbles) + " " + DIR_NAME[move.direction]


def play_game(model, opponent, color, seed):
    """Rozgrywa partię; zwraca listę kroków agenta i końcowy stan."""
    rng = random.Random(seed)
    state = GameState()
    for _ in range(4):
        state = state.play(rng.choice(state.legal_moves()))
    c = model.capture_reward
    steps = []
    while not state.is_terminal:
        if state.to_move != color:
            state = state.play(opponent.select_move(state))
            continue
        cands = afterstates(state, color, c, model.draw_reward)
        chosen, _ = model._choose(cands, explore=False)
        idx = next(i for i, x in enumerate(cands) if x is chosen)
        move = state.legal_moves()[idx]
        state = state.play(move)
        step = {
            "board": state.board, "ply": state.ply, "move": move_name(move),
            "moved_to": [i + move.direction for i in move.marbles],
            "terminal": chosen.terminal, "V": float(model._values([chosen])[0]), "phi": chosen.potential,
            "ag_capture": c * move.captured, "ag_terminal": chosen.reward - c * move.captured,
            "op_capture": 0.0, "op_terminal": 0.0, "reply": "—",
        }
        if not state.is_terminal:
            lost_before = state.lost[color]
            reply = opponent.select_move(state)
            state = state.play(reply)
            step["reply"] = move_name(reply)
            step["op_capture"] = -c * (state.lost[color] - lost_before)
            step["op_terminal"] = terminal_reward(state, color, model.draw_reward)
        step["lost_own"], step["lost_opp"] = state.lost[color], state.lost[-color]
        steps.append(step)
    return steps, state


def transitions(steps, beta, gamma):
    """Składniki nagrody, cel i błąd TD dla przejść s'_t → s'_{t+1} (jak w TDLambda.learn)."""
    rows = []
    for t, s in enumerate(steps):
        if s["terminal"]:  # partia skończyła się ruchem agenta: brak przejścia z tego stanu
            break
        nxt = steps[t + 1] if t + 1 < len(steps) else None
        phi_next = nxt["phi"] if nxt is not None and not nxt["terminal"] else 0.0
        v_next = nxt["V"] if nxt is not None and not nxt["terminal"] else 0.0
        capture = s["op_capture"] + (nxt["ag_capture"] if nxt else 0.0)
        result = s["op_terminal"] + (nxt["ag_terminal"] if nxt else 0.0)
        shaping = beta * (gamma * phi_next - s["phi"])
        r = capture + result + shaping
        rows.append({"capture": capture, "result": result, "shaping": shaping, "r": r,
                     "target": r + gamma * v_next, "delta": r + gamma * v_next - s["V"]})
    return rows


def hex_xy(index: int):
    row, col = divmod(index, 11)
    return col + row / 2, -row * math.sqrt(3) / 2


def show(steps, rows, final, color, model, title, png=None, step=0):
    import os

    import matplotlib
    if png:
        matplotlib.use("Agg")
    else:
        # venv na Windows nie znajduje Tcl/Tk bazowego Pythona (TclError: init.tcl) — wskazujemy go jawnie
        for var, sub in (("TCL_LIBRARY", "tcl8.6"), ("TK_LIBRARY", "tk8.6")):
            path = os.path.join(sys.base_prefix, "tcl", sub)
            if var not in os.environ and os.path.isdir(path):
                os.environ[var] = path
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle
    from matplotlib.widgets import Slider

    n = len(steps)
    x = np.arange(len(rows))
    get = lambda k: np.array([r[k] for r in rows])  # noqa: E731
    fig = plt.figure(figsize=(17, 9.5))
    fig.suptitle(title, color=INK, fontsize=12)
    gs = fig.add_gridspec(3, 3, width_ratios=[1.25, 1, 1], left=0.03, right=0.98, top=0.9, bottom=0.12,
                          wspace=0.28, hspace=0.45)
    ax_board = fig.add_subplot(gs[:, 0])
    axes = [fig.add_subplot(gs[i, j]) for i in range(3) for j in (1, 2)]
    for ax in axes:
        ax.grid(True, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
        ax.tick_params(colors=INK2, labelsize=8)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(GRID)
        ax.axhline(0, color=INK2, linewidth=0.6)
        ax.set_xlabel("krok agenta t", color=INK2, fontsize=8)

    # 1. składniki nagrody (słupki skumulowane osobno dla dodatnich i ujemnych)
    ax = axes[0]
    pos, neg = np.zeros(len(rows)), np.zeros(len(rows))
    for key, col, label in (("capture", BLUE, "kule c·(Δk_przec − Δk_wł)"), ("result", ORANGE, "wynik partii R_koniec"),
                            ("shaping", AQUA, "kształtowanie F = β(γΦ′ − Φ)")):
        v = get(key)
        bottom = np.where(v >= 0, pos, neg)
        ax.bar(x, v, bottom=bottom, width=0.8, color=col, label=label, linewidth=0)
        pos, neg = pos + np.clip(v, 0, None), neg + np.clip(v, None, 0)
    ax.set_title("Nagroda r w przejściu s′ₜ → s′ₜ₊₁", color=INK, fontsize=10, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="upper left")

    # 2. skumulowana nagroda
    ax = axes[1]
    ax.plot(x, np.cumsum(get("r")), color=BLUE, linewidth=2)
    ax.set_title("Skumulowana nagroda Σr (bez dyskonta)", color=INK, fontsize=10, loc="left")

    # 3. V i cel TD
    ax = axes[2]
    ax.plot(np.arange(n), [s["V"] for s in steps], color=BLUE, linewidth=2, label="V(s′ₜ) — ocena sieci")
    ax.plot(x, get("target"), color=ORANGE, linewidth=1.2, label="cel TD: r + γV(s′ₜ₊₁)")
    ax.set_ylim(-1.15, 1.15)
    ax.set_title("Ocena sieci i cel TD", color=INK, fontsize=10, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="lower left")

    # 4. błąd TD
    ax = axes[3]
    ax.bar(x, get("delta"), width=0.8, color=BLUE, linewidth=0)
    ax.set_title("Błąd TD δ = cel − V(s′ₜ)", color=INK, fontsize=10, loc="left")

    # 5. potencjał
    ax = axes[4]
    ax.plot(np.arange(n), [s["phi"] for s in steps], color=BLUE, linewidth=2)
    ax.set_title(f"Potencjał Φ(s′ₜ)  (β = {model.beta:g} w nagrodzie)", color=INK, fontsize=10, loc="left")

    # 6. utracone kule
    ax = axes[5]
    ax.step(np.arange(n), [s["lost_own"] for s in steps], where="post", color=BLUE, linewidth=2, label="agent")
    ax.step(np.arange(n), [s["lost_opp"] for s in steps], where="post", color=ORANGE, linewidth=2,
            label="przeciwnik")
    ax.set_ylim(-0.3, 6.3)
    ax.set_title("Utracone kule (po odpowiedzi przeciwnika)", color=INK, fontsize=10, loc="left")
    ax.legend(fontsize=7, frameon=False, loc="upper left")

    cursors = [ax.axvline(0, color=INK, linewidth=1, alpha=0.5) for ax in axes]

    # plansza
    ax_board.set_aspect("equal")
    ax_board.axis("off")
    cells = {}
    for i in PLAYABLE:
        cx, cy = hex_xy(i)
        ax_board.add_patch(Circle((cx, cy), 0.47, facecolor="#efefef", edgecolor="none", zorder=1))
        ax_board.text(cx, cy, to_string(i), ha="center", va="center", fontsize=6, color="#b0b0b0", zorder=2)
        cells[i] = Circle((cx, cy), 0.4, facecolor="none", edgecolor="none", linewidth=1.2, zorder=3)  # kula zakrywa podpis
        ax_board.add_patch(cells[i])
    xs, ys = zip(*(hex_xy(i) for i in PLAYABLE))
    ax_board.set_xlim(min(xs) - 0.8, max(xs) + 0.8)
    ax_board.set_ylim(min(ys) - 0.9, max(ys) + 0.8)
    info = ax_board.text(0.0, -0.02, "", transform=ax_board.transAxes, va="top", fontsize=9, color=INK,
                         family="monospace")

    def draw(t):
        t = int(t)
        s = steps[t]
        for i in PLAYABLE:
            v = s["board"][i]
            ring = i in s["moved_to"]
            fill = INK if v == BLACK else ("#ffffff" if v == WHITE else "none")
            edge = BLUE if ring else ("#999999" if v == WHITE else "none")
            cells[i].set(facecolor=fill, edgecolor=edge, linewidth=3 if ring else 1.2)
        r = rows[t] if t < len(rows) else None
        me = "czarne" if color == BLACK else "białe"
        lines = [f"krok {t}/{n - 1}   półruch {s['ply']}   agent: {me}",
                 f"ruch agenta: {s['move']}   odpowiedź: {s['reply']}",
                 f"V(s′) = {s['V']:+.3f}   Φ(s′) = {s['phi']:+.3f}   kule: stracone {s['lost_own']}, zbite {s['lost_opp']}"]
        if r:
            lines.append(f"r = {r['r']:+.3f} (kule {r['capture']:+.2f}, wynik {r['result']:+.2f}, F {r['shaping']:+.3f})"
                         f"   cel = {r['target']:+.3f}   δ = {r['delta']:+.3f}")
        else:
            lines.append("stan końcowy po ruchu agenta (V = 0)")
        info.set_text("\n".join(lines))
        for cur in cursors:
            cur.set_xdata([t, t])
        fig.canvas.draw_idle()

    slider = Slider(fig.add_axes([0.08, 0.035, 0.84, 0.025]), "krok", 0, n - 1, valinit=0, valstep=1,
                    color=BLUE)
    slider.on_changed(draw)

    def on_key(event):
        moves = {"right": 1, "left": -1, "up": 10, "down": -10}
        if event.key in moves:
            slider.set_val(min(max(slider.val + moves[event.key], 0), n - 1))
        elif event.key == "home":
            slider.set_val(0)
        elif event.key == "end":
            slider.set_val(n - 1)

    def on_click(event):
        if event.inaxes in axes and event.xdata is not None:
            slider.set_val(min(max(round(event.xdata), 0), n - 1))

    fig.canvas.mpl_connect("key_press_event", on_key)
    fig.canvas.mpl_connect("button_press_event", on_click)
    slider.set_val(step)
    draw(step)
    if png:
        fig.savefig(png, dpi=110)
    else:
        plt.show()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model")
    parser.add_argument("--opponent", default="alphabeta2", help="random | alphabeta1 | alphabeta2 | model:<zip>")
    parser.add_argument("--color", default="black", choices=("black", "white"))
    parser.add_argument("--seed", type=int, default=0, help="pierwsze ziarno otwarcia; kolejne aż do partii bez remisu")
    parser.add_argument("--tries", type=int, default=40)
    parser.add_argument("--png", help="zamiast okna zapisz obraz (dla kroku --step)")
    parser.add_argument("--step", type=int, default=0)
    parser.add_argument("--result", default="any", choices=("any", "win", "loss"), help="jakiej partii szukać")
    parser.add_argument("--json", help="zamiast okna dopisz partię do pliku JSON (lista partii, np. dla strony WWW)")
    args = parser.parse_args()

    model = TDLambda.load(args.model, device="cpu")
    color = BLACK if args.color == "black" else WHITE
    for seed in range(args.seed, args.seed + args.tries):
        steps, final = play_game(model, make_opponent(args.opponent, seed=seed), color, seed)
        print(f"ziarno {seed}: {final.ply} półruchów, zwycięzca {final.winner}")
        if final.winner is not None and args.result in ("any", "win" if final.winner == color else "loss"):
            break
    else:
        sys.exit(f"Brak rozstrzygniętej partii w {args.tries} próbach")
    rows = transitions(steps, model.beta, model.gamma)
    # samokontrola: suma składnika „kule” = c · końcowy bilans kul
    balance = final.lost[-color] - final.lost[color]
    expected = model.capture_reward * balance - steps[0]["ag_capture"]  # pierwszy ruch nie ma przejścia „do”
    assert abs(sum(r["capture"] for r in rows) - expected) < 1e-9, "niespójny rozkład nagrody"
    won = "wygrana" if final.winner == color else "porażka"
    title = (f"{Path(args.model).parent.name} vs {args.opponent} — {won} agenta, {final.ply} półruchów, "
             f"ziarno {seed}   (γ = {model.gamma}, β = {model.beta:g}, c = {model.capture_reward}, "
             f"r_remis = {model.draw_reward})")
    if args.json:
        export_json(args.json, steps, rows, final, color, model, args, seed, won)
    else:
        show(steps, rows, final, color, model, title, args.png, min(args.step, len(steps) - 1))


def export_json(path, steps, rows, final, color, model, args, seed, won):
    """Dopisuje partię do pliku JSON: plansza jako napis 61 znaków ('b', 'w', '.') w kolejności PLAYABLE."""
    import json
    sym = {BLACK: "b", WHITE: "w", 0: "."}
    pos = {i: k for k, i in enumerate(PLAYABLE)}
    game = {
        "model": Path(args.model).parent.name, "opponent": args.opponent, "color": "black" if color == BLACK else "white",
        "result": won, "plies": final.ply, "seed": seed, "gamma": model.gamma, "beta": model.beta,
        "c": model.capture_reward, "draw": model.draw_reward,
        "steps": [{"b": "".join(sym[s["board"][i]] for i in PLAYABLE), "ply": s["ply"], "move": s["move"],
                   "reply": s["reply"], "moved": [pos[i] for i in s["moved_to"]], "V": round(s["V"], 4),
                   "phi": round(s["phi"], 4), "lo": s["lost_own"], "lp": s["lost_opp"]} for s in steps],
        "rows": [{k: round(v, 4) for k, v in r.items()} for r in rows],
    }
    games = json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else []
    games.append(game)
    Path(path).write_text(json.dumps(games, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"zapisano partię do {path} (partii w pliku: {len(games)})")


if __name__ == "__main__":
    main()
