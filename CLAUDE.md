# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Kontekst projektu

Projekt zaliczeniowy z przedmiotu *Uczenie się ze wzmocnieniem* (WEiI PRz, 2026/2027): agent grający w Abalone, uczony TD(λ). Cała dokumentacja, raport i komunikaty są po polsku — pisz po polsku.

Stan: zakończony etap E1 (temat + formalizacja). **Kodu jeszcze nie ma** — środowisko, agenci i eksperymenty to etapy E2–E3 (patrz `README.md`, sekcja *Status*). Brak więc komend build/test; po dodaniu kodu uzupełnij ten plik.

Docelowa struktura repo (z szablonu raportu, sekcja 4.1): `src/`, `experiments/`, `report/`, `results/`, `README.md`. Szablon instrukcji uruchomienia zakłada Pythona z `venv` + `requirements.txt`.

## RAG-2 AI training tool (submoduł)

`rag-2-ai-training-tool/` to submoduł gita (gałąź `dev`, https://github.com/KN-GEST-ongit/rag-2-ai-training-tool), czyli trener RL oparty na rl-baselines3-zoo (stable-baselines3 1.5, sb3_contrib 1.5, gym 0.21). Nie edytuj go bez potrzeby: to cudzy kod.

- Po sklonowaniu: `git submodule update --init`; aktualizacja do najnowszego `dev`: `git submodule update --remote`.
- Środowisko: `.venv` w katalogu głównym, **Python 3.9** (`py -3.9 -m venv .venv`), następnie `pip==21.1.2 setuptools==66 wheel==0.38.0` (stare wersje wymagane przez gym 0.21), `torch==1.11.0` z indeksu CPU (`--extra-index-url https://download.pytorch.org/whl/cpu`), a potem reszta `rag-2-ai-training-tool/requirements.txt` bez linii z torch. Wersja `+cu113` z requirements nie obsługuje GPU RTX 5070 Ti (Blackwell), więc nie ma sensu jej instalować.
- Uruchamianie (z katalogu `rag-2-ai-training-tool/`, wyniki trafiają do `logs/` i `trained-agents/{ALGO}/{env_id}_{n}/`):
  - `../.venv/Scripts/python.exe train.py --env <EnvId-v0> --algo PPO [--n-timesteps N]`
  - `../.venv/Scripts/python.exe evaluate.py --env <EnvId-v0> --algo PPO --deterministic`
  - `../.venv/Scripts/python.exe enjoy.py --env <EnvId-v0> --algo PPO --deterministic`
- Środowisko musi być zarejestrowane w rejestrze gym (narzędzie rejestruje własne w `src/__init__.py`, wpis `entry_point='src.envs.<moduł>:<Klasa>'`). Hiperparametry: `hyperparams/{ALGO}.yml`, klucz = id środowiska. Środowiska `Websocket*` dziedziczą po `WebsocketEnv` (`src/envs/web_env.py`) i komunikują się z grą w przeglądarce przez `ws://localhost:<port>/ws/agent/` (JSON).
- Uwaga: narzędzie zakłada jednoagentowe API gym i algorytmy SB3. Specyfikacja z raportu (TD(λ) na stanach po akcji, interfejs w stylu PettingZoo AEC) wymaga do niego adaptera.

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
- Ruchy grup 1–3 kul: *in-line* i *broadside*; sumito 2:1, **3:1** i 3:2 (sprawdzić, czy generator ruchów obsługuje 3:1). Broadside nie spycha.
- Koniec: 6 wypchniętych kul albo remis po 200 półruchach.

**Środowisko:** interfejs dla gier turowych dwóch graczy w stylu PettingZoo AEC (nie Gymnasium): obserwacja, lista legalnych ruchów, nagroda dla gracza na ruchu. Zasady gry pokryte testami jednostkowymi. Możliwy start od środka partii (20–60 półruchów) i końcówek (każdy stracił 3–5 kul) z puli pozycji z partii AlphaBeta vs AlphaBeta z ~10% losowych ruchów; harmonogram startów końcówki/środek/start od 60/30/10% do 10/30/60%. Ewaluacja zawsze od pozycji standardowej.

**Agent:** sieć wartości V(s') oceniająca **stan po akcji** (afterstate), kodowany z perspektywy agenta (przy grze białymi plansza obrócona o 180°, ten sam model dla obu kolorów). Obserwacja = 125 liczb: plansza własna 61×{0,1}, plansza przeciwnika 61×{0,1}, utracone kule własne /6, utracone kule przeciwnika /6, numer półruchu /200. Bez kodowania ±1 na jednej planszy.
- Uczenie TD(λ), λ = 0,7, γ = 0,99 liczone w **krokach agenta** (krok = 2 półruchy, przejście s'_t → s'_{t+1}); wybór ε-zachłanny.
- Nagroda: `r = R_koniec + c·(Δk_przec − Δk_wł) + F_t`, R_koniec = ±1, r_remis = 0 (wariant −0,2), c = 0,1; kształtowanie potencjałem `F_t = β(γΦ(s'_{t+1}) − Φ(s'_t))`, β = 0,05, `Φ = 0,4·C + 0,4·T + 0,2·L` (różnice agent−przeciwnik: kule w promieniu 2 od środka / trójkąty / szeregi 3 kul, każda znormalizowana przez maksimum).
- Reguła wyboru ruchu: `a = argmax[r_ag(s,a) + γ(βΦ(s'(a)) + V(s'(a)))]`, V = 0 dla stanu terminalnego; r_ag zawiera zbite kule, wygraną lub remis osiągnięty tym ruchem.
- Trening etapami: agent losowy → AlphaBeta głębokości 2 → gra z drugim modelem / zamrożoną wcześniejszą wersją; przejście dalej po wygrywaniu większości partii.

**Ocena:** serie po 500 partii (250 każdym kolorem), 4 losowe półruchy otwierające, punkty (1 / ½ / 0), odsetek remisów, bilans kul. Sukces: ≥85% punktów vs agent losowy i >50% vs AlphaBeta d=2; AlphaBeta d=3 jako pomocniczy przeciwnik spoza treningu. Wariant kontrolny bez formacji (β = 0).
