# Frontend gry Abalone (RAG-2 games)

- `web/` – zbudowana aplikacja podglądowa [rag-2-games](https://github.com/KN-GEST-ongit/rag-2-games) (`ng build`, gałąź `issue-74`), serwowana przez `play_server.py` – nie trzeba Node.js.
- `abalone/` – źródła komponentu gry (`projects/rag-2-games-lib/src/lib/games/abalone/`); kompilują się tylko w projekcie rag-2-games.

## Gra z agentem

1. Z katalogu głównego repozytorium:
   ```
   .venv\Scripts\python.exe play_server.py models\td_lambda.zip
   ```
   Zamiast ścieżki można podać `random` albo `alphabeta2`; port: `--port` (domyślnie 8001).
2. Otwórz http://localhost:8001/game/abalone.
3. **PLAYERS** → przy kolorze agenta wybierz `SOCKET` (drugi kolor zostaje `KEYBOARD`).
4. **AI SOCKET** → w polu *Custom model address* wpisz `ws://localhost:8001/ws/agent/` → **Connect** → **Start data exchange**.
5. Grasz drugim kolorem z klawiatury (Q W E D S A – kursor, spacja – zaznacz, Enter – zatwierdź; `I` – pomoc).

Komunikat „AI service error” dotyczy listy gotowych modeli z serwera RAG-2 i można go zignorować.

Protokół: gra wysyła stan (`board` w notacji `E5`, `currentPlayer`, `phase`, `deadMarbles`), serwer odpowiada `{"marbles": [...], "direction": 1..6}`. Gracz 0 = białe, 1 = czarne. Model gra wzorem (2), bez przeszukiwania. Trzecie wystąpienie tej samej pozycji gra kończy remisem (tak jak silnik w `abalone_rl`).

Aktualizacja `web/` po zmianach w grze: w rag-2-games `npx ng build --output-path <katalog>`, potem skopiuj `<katalog>/browser` do `frontend/web`.
