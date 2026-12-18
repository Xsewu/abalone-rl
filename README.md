# abalone-rl

Agent grający w **Abalone**, uczony ze wzmocnieniem. Projekt realizowany w ramach przedmiotu
*Uczenie się ze wzmocnieniem* (WEiI, Politechnika Rzeszowska, 2026/2027).

**Autor:** Ignacy Janus

## Opis projektu

Abalone to dwuosobowa, deterministyczna gra planszowa z pełną informacją, rozgrywana na
heksagonalnej planszy z 61 polami. Celem gry jest wypchnięcie sześciu kul przeciwnika poza planszę.

Celem projektu jest zbudowanie agenta, który uczy się grać w Abalone na podstawie rozegranych
partii, bez ręcznie zakodowanej strategii wyboru ruchu, a następnie porównanie go z agentami
bazowymi.

- **Algorytm uczenia:** TD(λ) z siecią wartości stanu po ruchu, wybór akcji strategią ε-zachłanną.
- **Trening:** gra z samym sobą od początku (najlepszy dotąd wariant); warianty z agentem losowym i AlphaBetą jako przeciwnikiem są w planie eksperymentów.
- **Ocena:** serie partii przeciwko agentowi losowemu oraz agentom AlphaBeta o głębokości 2 i 3.

Remis: po 300 półruchach albo przy trzecim wystąpieniu tej samej pozycji. Pełna formalizacja problemu (stan, akcje, funkcja nagrody, warunki zakończenia epizodu)
znajduje się w raporcie.

## Struktura repozytorium

| Katalog | Zawartość |
|---|---|
| `abalone_rl/` | pakiet projektu: silnik gry (`engine/`), środowisko Gymnasium (`env/`), agenci (`agents/`), obserwacja i potencjał formacji (`features.py`) |
| `experiments/` | budowa puli pozycji startowych, maksima formacji, wizualizacja partii, wyniki agentów bazowych |
| `tests/` | testy jednostkowe (pytest) |
| `hyperparams/` | hiperparametry treningu dla narzędzia RAG-2 |
| `data/positions.npz` | pula pozycji startowych (środek partii i końcówki) |
| `models/td_lambda.zip` | najlepszy wytrenowany model |
| `rag-2-ai-training-tool/` | submoduł: narzędzie treningowe RAG-2 (gałąź `issue-1`) |
| `train.py`, `evaluate.py` | trening i ocena agenta |
| `play_server.py`, `frontend/` | gra z agentem w przeglądarce (frontend Abalone z RAG-2 games) |
| `Raport każda wersja aktualizacji/` | kolejne wersje raportu projektowego |
| `Transkrypcje/` | transkrypcje rozmów z narzędziami AI (sekcja *Wsparcie AI*) |

## Uruchomienie

Python 3.13 (przykłady dla Windows):

```
git clone --recurse-submodules https://github.com/Xsewu/abalone-rl
cd abalone-rl
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest
```

Biblioteki są w `requirements.txt` (wymagania narzędzia RAG-2 z poprawkami pod Pythona 3.13). Nie trzeba zmieniać żadnych ścieżek: wszystkie polecenia uruchamia się z katalogu głównego repozytorium.

Trening (wyniki w `trained-agents/` i `logs/`):

```
.venv\Scripts\python.exe train.py --env Abalone-Pool-v0 --algo TDLambda --hyperparams "beta:0.0" "self_play:True" "hidden_size:256" --n-timesteps 1000000 --save-freq 200000
```

Ziarno losowości: `"seed:2"` w `--hyperparams` (trening) i `--seed` (ocena; domyślnie 0, więc ta sama seria partii daje ten sam wynik).

Ocena (500 partii, połowa każdym kolorem, 4 losowe półruchy otwierające):

```
.venv\Scripts\python.exe evaluate.py models\td_lambda.zip --opponent alphabeta2 --games 500 --workers 8
```

Wyniki agentów bazowych między sobą (ten sam protokół):

```
.venv\Scripts\python.exe experiments\baselines_eval.py alphabeta2 random --workers 8
```

Gra z agentem w przeglądarce (bez Node.js), potem http://localhost:8001/game/abalone; szczegóły w `frontend/README.md`:

```
.venv\Scripts\python.exe play_server.py models\td_lambda.zip
```

## Status

- [x] E1: temat, repozytorium i formalizacja problemu
- [x] E2: środowisko, agent bazowy i plan eksperymentów
- [ ] E3: finalny agent, eksperymenty i raport
- [ ] E4: poprawki i domknięcie projektu
