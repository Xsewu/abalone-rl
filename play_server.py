"""Serwer websocket: agent gra w przeglądarce w Abalone z RAG-2 games (frontend w ``frontend/abalone``).

Serwer udostępnia też zbudowaną grę (``frontend/web``): http://localhost:<port>/game/abalone.

Gra wysyła stan (``state.board`` w notacji 'E5', ``currentPlayer``, ``phase``, ``deadMarbles``),
serwer odpowiada ruchem (remis przy trzykrotnym powtórzeniu ogłasza sama gra) ``{"marbles": [...], "direction": 1..6}``. W grze podaj adres
``ws://localhost:<port>/ws/agent/``; ``playerId`` 0 = białe, 1 = czarne (jak w starych botach).

    .venv/Scripts/python.exe play_server.py models/td_lambda.zip
    .venv/Scripts/python.exe play_server.py alphabeta2
"""

import argparse
import json
import os

import tornado.ioloop
import tornado.web
import tornado.websocket

from abalone_rl.agents.baselines import AlphaBetaAgent, RandomAgent
from abalone_rl.engine import BLACK, WHITE
from abalone_rl.engine.board import empty_board, initial_board, to_index, to_string
from abalone_rl.engine.game import GameState

COLORS = {"BLACK": BLACK, "WHITE": WHITE}
WEB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend", "web")


class AppHandler(tornado.web.StaticFileHandler):
    """Pliki gry; ścieżki aplikacji Angulara (np. /game/abalone) dostają index.html."""

    def validate_absolute_path(self, root, absolute_path):
        if not os.path.isfile(absolute_path):
            absolute_path = os.path.join(root, "index.html")
        return super().validate_absolute_path(root, absolute_path)


def to_state(s: dict, ply: int) -> GameState:
    """Stan gry z komunikatu frontendu."""
    board = empty_board()
    for coord, color in s.get("board", {}).items():
        if str(color).upper() in COLORS:
            board[to_index(coord)] = COLORS[str(color).upper()]
    dead = s.get("deadMarbles", {})
    return GameState(
        board=tuple(board),
        to_move=COLORS[str(s["currentPlayer"]).upper()],
        captured=((BLACK, int(dead.get("BLACK", 0))), (WHITE, int(dead.get("WHITE", 0)))),
        ply=ply,
    )


class AgentHandler(tornado.websocket.WebSocketHandler):
    def initialize(self, agent):
        self.agent = agent
        self.last_board = None
        self.turns = 0

    def check_origin(self, origin):
        return True

    def open(self):
        print("Gra połączona", flush=True)

    def on_close(self):
        print("Gra rozłączona", flush=True)

    def on_message(self, message):
        data = json.loads(message)
        if "move" in data or "action" in data:  # ruch z klawiatury — odesłany, żeby sterowanie ręczne działało
            self.write_message(json.dumps({**data, "name": "abalone"}))
            return
        s = data.get("state", {})
        player_id = data.get("playerId", 0)
        me = "WHITE" if player_id == 0 else "BLACK"
        if str(s.get("phase", "")).upper() != "SELECT" or str(s.get("currentPlayer", "")).upper() != me or s.get("isGameOver"):
            return
        state = to_state(s, 0)
        # Gra wysyła stan wielokrotnie — nowa tura to dopiero inna plansza.
        if state.board != self.last_board:
            self.turns = 0 if list(state.board) == initial_board() else self.turns + 1
            self.last_board = state.board
        # shortcut: frontend nie podaje numeru półruchu, liczony z tur widzianych przez serwer; zły przy dołączeniu w trakcie partii
        ply = 2 * self.turns + (1 if me == "WHITE" else 0)
        state = GameState(board=state.board, to_move=state.to_move, captured=state.captured, ply=ply)
        if not state.legal_moves():
            return
        move = self.agent.select_move(state)
        self.write_message(json.dumps({
            "marbles": [to_string(i) for i in move.marbles],
            "direction": move.direction_idx,
            "move": move.direction_idx,
            "playerId": player_id,
            "name": "abalone",
        }))


def make_agent(spec: str):
    if spec == "random":
        return RandomAgent()
    if spec.startswith("alphabeta"):
        return AlphaBetaAgent(int(spec[len("alphabeta"):] or 2))
    from abalone_rl.agents.td_lambda import TDLambda

    model = TDLambda.load(spec)
    model.search_depth = 1  # gra wzorem (2), bez przeszukiwania
    return model


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("agent", help="ścieżka do modelu .zip, 'random' albo 'alphabeta<d>'")
    parser.add_argument("--port", type=int, default=8001)
    args = parser.parse_args()
    app = tornado.web.Application([
        (r"/ws/agent/", AgentHandler, dict(agent=make_agent(args.agent))),
        (r"/(.*)", AppHandler, dict(path=WEB, default_filename="index.html")),
    ])
    app.listen(args.port)
    print(f"Gra: http://localhost:{args.port}/game/abalone", flush=True)
    print(f"Agent {args.agent}: ws://localhost:{args.port}/ws/agent/", flush=True)
    tornado.ioloop.IOLoop.current().start()


if __name__ == "__main__":
    main()
