# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Kontekst projektu

Projekt zaliczeniowy z przedmiotu *Uczenie się ze wzmocnieniem* (WEiI PRz, 2026/2027): agent grający w Abalone, uczony TD(λ). Cała dokumentacja, raport i komunikaty są po polsku — pisz po polsku.

Stan: zakończony etap E1 (temat + formalizacja), trwa E2. Są: silnik gry, agenci bazowi, cechy/Φ, środowisko Gymnasium, pierwsza działająca wersja agenta TD(λ) i skrypt oceny. Brak: etapów treningu (AlphaBeta, gra z samym sobą), startów od środka partii/końcówek, eksperymentów.

Kod projektu to pakiet `abalone_rl/` (nie `src/` — tę nazwę zajmuje pakiet narzędzia RAG-2):
- `abalone_rl/engine/board.py` — plansza 121 pól, generator ruchów (`legal_moves`, `apply_move`), notacja `'E5'` ↔ indeks, `rotate180`. Funkcje działają na zwykłych listach/krotkach, bez stanu.
- `abalone_rl/engine/game.py` — `GameState` (niemutowalny): plansza, gracz na ruchu, utracone kule, licznik półruchów, wygrana po 6 zbiciach, remis po 200 półruchach. `Move.board` to od razu plansza po ruchu (stan po akcji).
- Silnik przeniesiono z wcześniejszego projektu (`../abalone wersja pierwsza/rag-2-ai-training-tool-issue-1/src/envs/abalone_structure.py`; tam też stary `WebsocketAbalone` do gry w przeglądarce RAG-2).
- `abalone_rl/agents/baselines.py` — `RandomAgent`, `AlphaBetaAgent(depth)` (negamax + alfa-beta, ocena: kule + centrum + spójność). Wspólny interfejs agenta: `select_move(state) -> Move`.
- `abalone_rl/features.py` — obserwacja 125 cech z perspektywy gracza (`observation`, odwrotność `decode_observation`), układ kanoniczny (białe: obrót 180°), potencjał Φ (`potential`) ze stałymi `C_MAX=14`, `T_MAX=16`, `L_MAX=16` (wyznaczone przez `experiments/formation_maxima.py`).
- `abalone_rl/env/` — `AbaloneEnv` (Gymnasium, id `Abalone-v0`, rejestrowane przy imporcie `abalone_rl.env`): krok = ruch agenta + odpowiedź przeciwnika (`opponent`: `"random"`, `"alphabeta2"` lub obiekt agenta, `set_opponent()` między etapami). `action_masks()` (MaskablePPO), `legal_afterstates()` (dla TD(λ): akcja, obserwacja po ruchu, r_ag, terminal, Φ). Akcje: stałe `Discrete(1734)` = pary (grupa w linii, kierunek) w układzie kanonicznym (`env/actions.py`). Nielegalna akcja → `ValueError`. Remis na limicie to `terminated`, nie `truncated`.
- `abalone_rl/agents/td_lambda.py` — `TDLambda(BaseAlgorithm)`: sieć `ValueNet` (125 → 128 tanh → 1, wyjście liniowe), ślady na każdy parametr bez optymalizatora, wybór ruchu wzorem (2), po ruchu eksploracyjnym pomija aktualizację i zeruje ślady; przegrana po ruchu przeciwnika daje końcową aktualizację ostatniego stanu po akcji. `predict` odtwarza pozycję z obserwacji (`decode_observation`), więc działa bez env. Kandydaci ruchów: `abalone_rl.env.afterstates(state, player, ...)` — wspólne dla `learn`, `predict` i `AbaloneEnv.legal_afterstates`. Uczy na CPU (mała sieć, ok. 85 kroków/s, ograniczeniem jest silnik w Pythonie).
- `train.py` (katalog główny) — launcher narzędzia RAG-2: dodaje submoduł do `sys.path`, rejestruje `Abalone-v0`, dopisuje `TDLambda` do `ALGORITHMS` i woła `src.train.train()`. Hiperparametry w `hyperparams/{ALGO}.yml` w katalogu głównym, np. `.venv/Scripts/python.exe train.py --env Abalone-v0 --algo TDLambda --n-timesteps 200000` (także `--algo MaskablePPO`).
- `evaluate.py` (katalog główny) — ocena według raportu: `.venv/Scripts/python.exe evaluate.py <model.zip> --opponent alphabeta2 --games 500` (połowa partii każdym kolorem, 4 losowe półruchy, punkty ± 95% CI, remisy, bilans kul). `evaluate.py` z narzędzia RAG-2 nie zna `TDLambda` — używaj tego.

Testy: `.venv/Scripts/python.exe -m pytest` (pojedynczy: `-m pytest tests/test_engine.py::test_sumito_pushes`). Szybkość: silnik ok. 2000 półruchów/s w losowych partiach, AlphaBeta d=2 ok. 0,05 s/ruch, d=3 ok. 0,5 s/ruch (w pozycji startowej).

## RAG-2 AI training tool (submoduł)

`rag-2-ai-training-tool/` to submoduł gita (https://github.com/KN-GEST-ongit/rag-2-ai-training-tool), gałąź **`issue-1`** (Python 3.13, Gymnasium 1.2, stable-baselines3 2.7, sb3-contrib 2.7), czyli trener RL oparty na rl-baselines3-zoo. Nie edytuj go bez potrzeby: to cudzy kod. Gałąź `dev` to stara wersja (gym 0.21, SB3 1.5) — nie używamy.

- Po sklonowaniu: `git submodule update --init`; aktualizacja: `git submodule update --remote`.
- Środowisko: `.venv` w katalogu głównym, **Python 3.13** (`py -3.13 -m venv .venv`), potem `rag-2-ai-training-tool/requirements.txt` z indeksem torcha zmienionym z `cu124` na `cu128` (dopiero cu128 obsługuje GPU RTX 5070 Ti / Blackwell) oraz `pytest`.
- Uruchamianie (z katalogu `rag-2-ai-training-tool/`, wyniki trafiają do `logs/` i `trained-agents/{ALGO}/{env_id}_{n}/`):
  - `../.venv/Scripts/python.exe train.py --env <EnvId-v0> --algo PPO [--n-timesteps N]`
  - `../.venv/Scripts/python.exe evaluate.py --env <EnvId-v0> --algo PPO --deterministic`
  - `../.venv/Scripts/python.exe enjoy.py --env <EnvId-v0> --algo PPO --deterministic`
- Algorytmy: słownik `ALGORITHMS` w `src/utils.py` narzędzia; parser `--algo` budowany jest wewnątrz `train()`, więc własny algorytm (TD(λ)) dopisuje się do słownika z launchera projektu przed wywołaniem `train()`, bez edycji submodułu. Narzędzie woła `Algo(policy=..., env=..., tensorboard_log=..., verbose=..., **hiperparametry)`, `learn`, `save`, `Algo.load(path)` i `predict(obs, deterministic)` (w `evaluate.py` bez env).
- Środowisko musi być zarejestrowane w rejestrze Gymnasium. Hiperparametry: `hyperparams/{ALGO}.yml` (klucz = id środowiska) albo własny plik przez `--conf-file`. Środowiska `Websocket*` dziedziczą po `WebsocketEnv` (`src/envs/web_env.py`) i komunikują się z grą w przeglądarce przez `ws://localhost:<port>/ws/agent/` (JSON).
- Szczegóły integracji TD(λ) z SB3 i środowiska z przeciwnikiem: `reports/TD lambda w stable baselines3.md` (pisane pod SB3 1.5 — w SB3 2.x m.in. `policy_aliases` zamiast `policy_base`, Gymnasium: `reset()` zwraca `(obs, info)`, `step()` zwraca `terminated`/`truncated`).

## Raport (LaTeX)

- Źródła raportu są **tylko w zipie** w `Raport każda wersja aktualizacji/` (obok skompilowanego PDF). Główny plik: `raport_abalone.tex`; `article_style.tex`, `colors.tex`, `listings.tex`, `macros.tex` to styl szablonu uczelni; rysunki PNG (300 dpi).
- Edycja: rozpakuj do katalogu tymczasowego, edytuj, skompiluj i zaktualizuj **zarówno zip, jak i PDF** (te same nazwy plików).
- Kompilacja (MiKTeX jest zainstalowany): `pdflatex raport_abalone.tex` dwukrotnie (spis treści, `\ref`). Bibliografia to wbudowane `thebibliography` — bez BibTeX-a. Po edycji sprawdź, czy w PDF nie ma `[?]` (zdarzyło się przy przypadkowym usunięciu wpisu `\bibitem`).
- Konwencje redakcyjne:
  - nierozdzielające spacje `~` po jednoliterowych słowach i przed `\cite`/`\ref` (np. `z~agentem`),
  - podpis tabeli/rysunku nad obiektem, pogrubiony; floaty z `[H]` (pakiet `float`),
  - pod każdym równaniem lista „gdzie:” z definicją każdego symbolu; symbole definiowane przed pierwszym użyciem,
  - `\TODO{...}` oznacza miejsca do uzupełnienia — usunąć przed oddaniem,
  - sekcje 1–3 opisują projekt koncepcyjnie: bez nazw klas, funkcji i plików z kodu.
- Treści odrzucone przez autora — nie wprowadzaj ich ponownie: metoda/zwrot „Monte Carlo” (używaj ogólnie „zwrot”), parametr ryzyka κ, nazwa programu „Abalearn” w tekście (tylko cytowania), TD-Gammon/AlphaZero, uczenie na pełnym zwrocie, wzór na G_t, losowanie przeciwników z puli. Sekcję 2.2 („Cel agenta”) napisał autor — nie zmieniaj jej bez prośby.

## Transkrypcje AI (sekcja „Wsparcie AI”)

Regulamin przedmiotu wymaga dokumentowania użycia AI. `Transkrypcje/` zawiera streszczenia rozmów w formacie: numerowane **Zapytanie** / **Odpowiedź**, a na końcu lista „Elementy zmienione lub odrzucone przez autora” (z osobnym punktem o błędach modelu). Nowe transkrypcje nazywaj `transkrypcja_czatu_DD-DD.MM.RRRR.md` i dopisz je do tabeli w sekcji *Wsparcie AI* raportu.

## Specyfikacja do implementacji (z raportu, sekcje 2–3)

Implementacja musi być zgodna z raportem; gdy kod wymusza zmianę założeń, zaktualizuj też raport.

**Silnik gry** (przenoszony z wcześniejszego projektu, oddzielony od agenta RL):
- Plansza: wektor 121 pól (siatka 11×11), 61 pól grywalnych; wartości: `99` ściana, `0` puste, `1` czarne, `-1` białe.
- Sąsiedztwo jako graf niejawny: 6 kierunków (NW, NE, E, SE, SW, W) = stałe przesunięcia indeksu (±1, ±10, ±11); ściany zastępują sprawdzanie granic.
- Ruchy grup 1–3 kul: *in-line* i *broadside*; sumito 2:1, 3:1 i 3:2 (pokryte testami w `tests/test_engine.py`; pozycja startowa ma 44 legalne ruchy). Broadside nie spycha.
- Koniec: 6 wypchniętych kul albo remis po 200 półruchach.

**Środowisko:** interfejs dla gier turowych dwóch graczy w stylu PettingZoo AEC (nie Gymnasium): obserwacja, lista legalnych ruchów, nagroda dla gracza na ruchu. Zasady gry pokryte testami jednostkowymi. Możliwy start od środka partii (20–60 półruchów) i końcówek (każdy stracił 3–5 kul) z puli pozycji z partii AlphaBeta vs AlphaBeta z ~10% losowych ruchów; harmonogram startów końcówki/środek/start od 60/30/10% do 10/30/60%. Ewaluacja zawsze od pozycji standardowej.

**Agent:** sieć wartości V(s') oceniająca **stan po akcji** (afterstate), kodowany z perspektywy agenta (przy grze białymi plansza obrócona o 180°, ten sam model dla obu kolorów). Obserwacja = 125 liczb: plansza własna 61×{0,1}, plansza przeciwnika 61×{0,1}, utracone kule własne /6, utracone kule przeciwnika /6, numer półruchu /200. Bez kodowania ±1 na jednej planszy.
- Uczenie TD(λ), λ = 0,7, γ = 0,99 liczone w **krokach agenta** (krok = 2 półruchy, przejście s'_t → s'_{t+1}); wybór ε-zachłanny.
- Nagroda: `r = R_koniec + c·(Δk_przec − Δk_wł) + F_t`, R_koniec = ±1, r_remis = 0 (wariant −0,2), c = 0,1; kształtowanie potencjałem `F_t = β(γΦ(s'_{t+1}) − Φ(s'_t))`, β = 0,05, `Φ = 0,4·C + 0,4·T + 0,2·L` (różnice agent−przeciwnik: kule w promieniu 2 od środka / trójkąty / szeregi 3 kul, każda znormalizowana przez maksimum).
- Reguła wyboru ruchu: `a = argmax[r_ag(s,a) + γ(βΦ(s'(a)) + V(s'(a)))]`, V = 0 dla stanu terminalnego; r_ag zawiera zbite kule, wygraną lub remis osiągnięty tym ruchem.
- Trening etapami: agent losowy → AlphaBeta głębokości 2 → gra z drugim modelem / zamrożoną wcześniejszą wersją; przejście dalej po wygrywaniu większości partii.

**Ocena:** serie po 500 partii (250 każdym kolorem), 4 losowe półruchy otwierające, punkty (1 / ½ / 0), odsetek remisów, bilans kul. Sukces: ≥85% punktów vs agent losowy i >50% vs AlphaBeta d=2; AlphaBeta d=3 jako pomocniczy przeciwnik spoza treningu. Wariant kontrolny bez formacji (β = 0).
