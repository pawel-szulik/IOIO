# IOIO | Inteligencja obliczeniowa

W projekcie TSP szukamy najkrótszej **zamkniętej trasy**. Każde miasto odwiedzamy raz i doliczamy powrót z ostatniego miasta do pierwszego. Instancja 29 służy do ćwiczeń i kontroli, a 48, 76 i 127 do eksperymentów projektowych.

| Co chcę zrobić | Od czego zacząć |
| --- | --- |
| Uruchomić projekt pierwszy raz | [Instalacja](#instalacja) |
| Obejrzeć wyniki lub przygotować wykresy do sprawozdania | [Wykresy i raporty](#wykresy-i-raporty) |
| Sprawdzić oba usprawnienia na 29 miastach | [Test B5](#test-b5) · [Opisy usprawnień](#opisy-usprawnień) |
| Wykonać zadanie z zajęć | [Laboratoria](#laboratoria) |
| Ułożyć siatkę lub uruchomić serię | [Konfiguracja YAML](#konfiguracja-yaml) · [Eksperymenty projektowe](#eksperymenty-projektowe) |
| Sprawdzić permutacje i wynik Solvera | [Wyniki i Excel](#wyniki-i-excel) |
| Zmienić kod lub zlecić zmianę AI | [Praca z kodem i AI](#praca-z-kodem-i-ai) · [Zadania zespołu](#zadania-zespołu) |

**Stan projektu.** Kod obsługuje osiem metod TSP. O tym, które z nich uruchomi główny program, decyduje [siatka eksperymentów](configs/tsp_experiments.yaml). Część PFSP jest w przygotowaniu. Pliki modelu PFSP, NEH i konfiguracji są na razie puste. [Wytyczne prowadzącego](wytyczne/) dotyczą obu części.

W razie problemów sprawdź [typowe błędy i brakujące wyniki](#gdy-czegoś-brakuje).

## Instalacja

W VS Code lub PyCharm otwórz katalog `IOIO` z plikami `pyproject.toml` i `uv.lock`. Wszystkie polecenia poniżej uruchamiaj w PowerShellu z tego katalogu. Potrzebujesz Pythona 3.12 lub nowszego.

```powershell
python --version
python -m pip install --user uv
python -m uv sync --locked
.\.venv\Scripts\python.exe -B -m Lab1.lab1
```

Jeśli masz już `uv`, pomiń instalację przez `pip`. Po zmianie zależności powtórz `python -m uv sync --locked`. Aktywacja środowiska nie jest potrzebna. W Linuxie i macOS odpowiednikiem programu jest `./.venv/bin/python`.

**Kontrola TSP 29.** Dla kolejności 1 do 29 oczekujemy **5752**. NN z miasta 1 daje **2258** (2145 + 113 za powrót), a najlepszy NN ze wszystkich startów daje **2134** ze startem w mieście 23.

- **VS Code** — `Ctrl+Shift+P` → `Python: Select Interpreter` → `.venv\Scripts\python.exe`.
- **PyCharm** — w konfiguracji uruchomieniowej wybierz interpreter z `.venv`, typ **Module name**, np. `Lab3.lab3`, parametry `b5 --size 29 --move-budget 30000` i **Working directory** wskazujący katalog `IOIO`.
- **Terminal** — używaj `-m` i nazwy modułu. Uruchomienie pojedynczego pliku z wnętrza `src/` może skończyć się błędem `No module named 'src'`.

## Wykresy i raporty

**Jeżeli masz już wyniki, zacznij tutaj.** Generator czyta zapisane dane. Do obejrzenia wyników nie trzeba ponownie uruchamiać całej siatki.

```powershell
.\.venv\Scripts\python.exe -B -m src.visualization.plot_generator --all --output "$env:TEMP\IOIO_raporty"
Start-Process "$env:TEMP\IOIO_raporty"
```

Dla zbiorczego CSV otwórz `tsp_all_results\raport\raport.html`. Wybierz instancję i dwie trasy albo przejdź do **Czas i jakość**. Wskaż punkt, by odczytać parametry konfiguracji. Tabelę można filtrować i sortować. Pod nią znajduje się galeria **Wykresy do sprawozdania**. HTML działa lokalnie bez internetu.

| Plik lub katalog | Do czego służy |
| --- | --- |
| `raport.html` | Interaktywna prezentacja dla CSV lub TXT bez filtra parametru |
| `raport.pdf` i PNG obok | Zestawienia, porównania tras i czasu obliczeń zależnie od dostępnych danych |
| `wykresy.pdf` i `wykresy/*.png` | Osobne wykresy jakości, czasu, odchylenia i różnicy względem Solvera. Pliki `U1` i `U2` dotyczą usprawnień |
| `parametry/*.png` | Dodatkowe wykresy każdego porównywalnego parametru po użyciu `--all --classic` |

### Wybór trybu

| Opcja | Działanie |
| --- | --- |
| `--all` | Szuka CSV w `results/raw_csv/` oraz plików typu `b5_tsp_29.csv` w `results/lab3/`. Pomija `*_best.csv` jako osobne źródła i preferuje zbiorczy CSV danej rodziny. Każdy zestaw ma osobny katalog |
| `--all --classic` | Pełny zestaw raportów i wykresów parametrów. Przy dużej siatce mogą powstać setki PNG |
| `--input PLIK --report` | Raport z jednego pliku. Domyślne wejście to `results/raw_csv/tsp_all_results.csv` |
| `--algorithm ihc --parameter k` | Filtr metody i parametru. Bez `--report` powstają zestawienia PNG. Dodaj `--classic`, aby uzyskać osobne wykresy |
| `--output KATALOG` | Zmienia miejsce zapisu. Domyślnie wyniki trafiają pod `results/plots/`. Przy `--all` powstają podkatalogi `<nazwa_pliku>/raport/` |
| `--solver-file PLIK` | Wskazuje inny skoroszyt z wynikami Solvera |

Do filtrowania wybierz jedno wejście. Tryb `--all` ignoruje `--input` i nie przyjmuje `--algorithm` ani `--parameter`. Raport z `--parameter` daje PNG i PDF bez interaktywnego HTML. Przy kilku wywołaniach z `--output` wybieraj osobne katalogi, żeby nie nadpisać raportów.

<details>
<summary>Gotowe polecenia dla pojedynczych wykresów, Lab 1 i Lab 2</summary>

```powershell
# Wszystkie raporty oraz wykresy parametrów w osobnym katalogu
.\.venv\Scripts\python.exe -B -m src.visualization.plot_generator --all --classic --output "$env:TEMP\IOIO_pelne"

# IHC na 48 miastach, osobno dla każdego rodzaju ruchu
.\.venv\Scripts\python.exe -B -m src.visualization.plot_generator --input results/raw_csv/tsp_48.csv --algorithm ihc --parameter k --classic

# Po wykonaniu A3 oraz B5
.\.venv\Scripts\python.exe -B -m src.visualization.plot_generator --input results/lab3/a3_tsp_29.csv --parameter pm --report
.\.venv\Scripts\python.exe -B -m src.visualization.plot_generator --input results/lab3/b5_tsp_29.csv --parameter algorithm --report
.\.venv\Scripts\python.exe -B -m src.visualization.plot_generator --input results/lab3/b5_tsp_29.csv --algorithm partial_ihc --parameter keep_ratio --report

# Lab 1 i Lab 2 wymagają jawnego wskazania pliku
.\.venv\Scripts\python.exe -B -m src.visualization.plot_generator --input Lab1/Lab1_wyniki_NN.xlsx --report
.\.venv\Scripts\python.exe -B -m src.visualization.plot_generator --input Lab2/wyniki_lab2_v2.txt --report
```

Lab 1 czyta arkusze `NN_*` i tworzy wykresy startów w PNG oraz PDF. Lab 2 czyta tekstowe zestawienia IHC, SA i TS. W tych danych brakuje odchylenia standardowego.

</details>

## Test B5

Ten test uruchamia oba usprawnienia na TSP 29. Dane i wykresy zapisuje w katalogu tymczasowym poza repo. Każde uruchomienie tworzy osobny katalog.

```powershell
$test = Join-Path $env:TEMP ("IOIO_B5_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
.\.venv\Scripts\python.exe -B -m Lab3.lab3 b5 --size 29 --move-budget 30000 --output "$test"
if ($LASTEXITCODE -eq 0) {
    .\.venv\Scripts\python.exe -B -m src.visualization.plot_generator --input "$test\b5_tsp_29.csv" --report --output "$test\raport"
    if ($LASTEXITCODE -eq 0) { Start-Process "$test\raport\raport.html" }
}
```

Sprawdź, czy obok siebie powstały `b5_tsp_29.csv` i `b5_tsp_29_best.csv`. Przy starcie w mieście 1 NN powinien dać **2258**, a NN po korekcie **2068**. W galerii U1 widać przecięcia, a w U2 zmianę minimum i średniej względem pełnego restartu.

**Limit 30 000 dotyczy testu na 29 miastach.** Jeśli pojawi się `No IHC restart reached`, zwiększ budżet dla wszystkich porównywanych wariantów danej instancji i powtórz serię. Sam CSV nie pozwala ustalić, ile restartów zaszło.

## Laboratoria

| Moduł lub zadanie | Zakres i wynik |
| --- | --- |
| [Lab1.lab1](Lab1/lab1.py) | NN z miasta 1 i ze wszystkich startów dla 29, 48, 76 i 127 miast. Wypisuje wyniki w terminalu |
| [Lab2.lab2](Lab2/lab2.py) | Przykład B0, wspinaczka, SA i siatka IHC, SA, TS. Pełny przebieg może trwać długo. Gotowy zapis jest w [wyniki_lab2_v2.txt](Lab2/wyniki_lab2_v2.txt) |
| [Lab3.lab3](Lab3/lab3.py) `a2` | Bazowy GA, TSP 29, jeden przebieg. Domyślne zadanie |
| `a3` | TSP 29, cztery wartości `pm` po 10 przebiegów |
| `b1` | TSP 29, porównania selekcji, krzyżowania, mutacji i elity. Każda konfiguracja ma 10 przebiegów. Powtarzająca się baza korzysta z tego samego wyniku |
| `b2` | Tylko wpisy `ga` z YAML. Bez `--size` uruchamia kolejno 48, 76 i 127. Opcja `--size 48` ogranicza serię do jednej instancji |
| `b5` | Zawsze NN i NN po korekcie z miasta 1, dodatkowo VNS i warianty IHC według konfiguracji. Domyślnie 29 miast, można wybrać 48, 76 lub 127 |

Poniższe polecenia uruchamiaj pojedynczo, zależnie od zadania.

```powershell
.\.venv\Scripts\python.exe -B -m Lab2.lab2
.\.venv\Scripts\python.exe -B -m Lab3.lab3 a2
.\.venv\Scripts\python.exe -B -m Lab3.lab3 a3
.\.venv\Scripts\python.exe -B -m Lab3.lab3 b1
```

Lab 3 zapisuje pary `<zadanie>_tsp_<n>.csv` i `<zadanie>_tsp_<n>_best.csv` w `results/lab3/`. Ponowne uruchomienie z tym samym zadaniem, rozmiarem i katalogiem zastępuje oba pliki. Parametr `--output` zmienia katalog. A1 i B0 są w [arkuszu Lab 3](Lab3/lab3_excel.xlsx), a kontrolę B4 opisuje sekcja [Wyniki i Excel](#wyniki-i-excel).

## Konfiguracja YAML

W [configs/tsp_experiments.yaml](configs/tsp_experiments.yaml) jeden element listy `experiments` to jedna konfiguracja. `default_runs` określa liczbę prób, a `base_seed` pierwsze ziarno. Pojedynczy eksperyment może nadpisać oba pola obok `algorithm`. Liczby dziesiętne zapisuj z kropką, a wartość pustą jako `null`.

<details>
<summary>Gotowy mały YAML do sprawdzenia B2 i B5 bez zmiany wspólnej siatki</summary>

Zapisz poniższy blok jako `test.yaml` w katalogu tymczasowym systemu Windows (`%TEMP%`). Małe liczby prób i pokoleń służą do kontroli działania.

```yaml
base_seed: 67
default_runs: 2
experiments:
  - algorithm: nn
    runs: 1
    params: {start: 0}
  - algorithm: geometric_nn
    runs: 1
    params: {start: 0}
  - algorithm: ihc
    params: {k: 2, mode: invert2, strategy: first}
  - algorithm: sa
    params: {t0: 100, alpha: 0.9, l_steps: 20, t_min: 1, mode: swap}
  - algorithm: ts
    params: {iterations: 10, tabu_length: 5, mode: insert, sample_size: 30}
  - algorithm: ga
    params: {population_size: 20, generations: 30, selection: tournament, tournament_size: 3, crossover: pmx, pc: 0.9, pm: 0.2, mode: invert2, elite_size: 1}
  - algorithm: vns
    params: {iterations: 3, max_no_improvement: 2, modes: [swap, insert, invert2], shake_steps: 2, local_mode: invert2, strategy: first}
  - algorithm: partial_ihc
    params: {move_budget: 30000, mode: invert2, strategy: first, keep_ratio: 0.0}
  - algorithm: partial_ihc
    params: {move_budget: 30000, mode: invert2, strategy: first, keep_ratio: 0.75}
```

```powershell
.\.venv\Scripts\python.exe -B -m Lab3.lab3 b2 --size 48 --config "$env:TEMP\test.yaml" --output "$env:TEMP\IOIO_test"
.\.venv\Scripts\python.exe -B -m Lab3.lab3 b5 --size 29 --config "$env:TEMP\test.yaml" --output "$env:TEMP\IOIO_test"
```

B2 wybiera z tego pliku GA. B5 dodaje VNS i oba warianty `partial_ihc` do swojej stałej pary NN. Przy `--move-budget` B5 zastępuje wpisy `partial_ihc` własną siatką pięciu wartości, zachowując wpisy VNS.

</details>

### Metody i parametry

| `algorithm` | Co robi i które parametry czyta |
| --- | --- |
| [nn](src/algorithms/constructive/nn.py) | Wybiera najbliższe nieodwiedzone miasto. `start: 0` oznacza miasto 1, `start: null` losuje start z ziarna próby |
| [geometric_nn](src/algorithms/improvements/improvement_1.py) | Usuwa przecięcia na rzucie MDS. Parametr `start` jak w NN |
| [ihc](src/algorithms/metaheuristics/ihc.py) | Wykonuje `k` wspinaczek z losowych startów. Używa `mode` i `strategy` |
| [partial_ihc](src/algorithms/improvements/improvement_2.py) | Kontroluje restarty przez `keep_ratio` od 0 do 1 i dodatni całkowity `move_budget`. Wymaga też `mode` i `strategy` |
| [sa](src/algorithms/metaheuristics/sa.py) | Symulowane wyżarzanie. `t0: null` uruchamia estymację temperatury. Ustaw `0 < alpha < 1`, dodatnie `l_steps` i `t_min` |
| [ts](src/algorithms/metaheuristics/ts.py) | Przeszukiwanie tabu. Ustaw `iterations`, `tabu_length`, `mode` i `sample_size`. Wartość `null` dla próbki oznacza pełne sąsiedztwo |
| [ga](src/algorithms/metaheuristics/ga.py) | Algorytm genetyczny. Ustaw `population_size`, `generations`, `selection`, `crossover`, `pc`, `pm`, `mode` i `elite_size` |
| [vns](src/algorithms/metaheuristics/custom.py) | Zmienia sąsiedztwo po braku poprawy. Wymaga `iterations`, `max_no_improvement`, listy co najmniej dwóch różnych `modes`, `shake_steps`, `local_mode` i `strategy` |

- [Ruchy](src/operators/neighborhoods.py) — `swap` zamienia dwie pozycje, `insert` przenosi element, `invert2` odwraca fragment. Poza mutacją GA dostępny jest też `adjacent_swap`. Strategia `first` przyjmuje pierwszą poprawę, `best` wybiera najlepszą z przejrzanych.
- [Selekcja GA](src/operators/selections.py) — `tournament` używa `tournament_size` (domyślnie 3), `rank` używa `s` z przedziału 1–2 (domyślnie 1.7), `roulette` używa `roulette_method` o wartości `inverse` lub `difference`. Rodzice mają różne indeksy. Jeśli istnieje inna permutacja, kod wybiera ją jako drugiego rodzica.
- [Krzyżowanie GA](src/operators/crossovers.py) — `ox`, `pmx`, `cx`. Do odtworzenia obliczeń z kartki służą `order_crossover_at` i `partially_mapped_crossover_at`. Indeksy cięcia liczymy od zera, oba końce należą do fragmentu.
- W GA `pc` i `pm` leżą w przedziale 0–1. Mutacja dotyczy dziecka. Elita przechodzi bez ponownej oceny. Ustaw `population_size >= 2`, `generations >= 1` i `0 <= elite_size < population_size`. Dla populacji `N`, liczby pokoleń `G` i elity `e` algorytm wykonuje `N + G × (N − e)` ocen funkcji celu, pomijając niezależną kontrolę wyniku w runnerze.

## Eksperymenty projektowe

1. **Sylwek** przygotowuje siatkę. Przy badaniu parametru zmieniamy jeden czynnik, zapisując pozostałe ustawienia, liczbę prób i ziarno. Sprawdź, co faktycznie zawiera YAML, zanim włączysz długie obliczenia.

```powershell
@'
from collections import Counter
from src.runner.experiment_runner import load_experiment_config

cfg = load_experiment_config("configs/tsp_experiments.yaml")
cases = cfg["experiments"]
runs = sum(int(e.get("runs", cfg["default_runs"])) for e in cases)
print(Counter(e["algorithm"] for e in cases))
print(len(cases), "konfiguracji,", runs, "uruchomien na instancje,", 3 * runs, "lacznie")
'@ | .\.venv\Scripts\python.exe -B -
```

2. **Paweł** sprawdza małą instancję i uruchamia pełną serię, gdy siatka jest gotowa. Przygotuj osobne wpisy dla każdej badanej metody. Główny program nie dodaje automatycznie GA, VNS ani usprawnień. B2 potrzebuje co najmniej jednego wpisu `algorithm: ga`.

Dla B2 wybierz jedną instancję lub pomiń `--size`, aby uruchomić wszystkie trzy. Jeśli wywołasz także `src.main` z tym samym YAML, GA zostanie policzony ponownie. B5 bez `--move-budget` bierze warianty IHC z YAML.

```powershell
# Tylko GA dla TSP 48. Wymaga wpisów ga we wspólnej siatce
.\.venv\Scripts\python.exe -B -m Lab3.lab3 b2 --size 48

# Oba usprawnienia dla TSP 29 z zapisem do results/lab3/
.\.venv\Scripts\python.exe -B -m Lab3.lab3 b5 --size 29 --move-budget 30000
```

> **Uwaga na zapis.** [src.main](src/main.py) czyta wspólny YAML i kolejno liczy TSP 48, 76 i 127. Może działać wiele godzin i zastępuje pliki wynikowe w repo. Zbiorczy CSV powstaje dopiero po zakończeniu całej serii. Do samego tworzenia wykresów użyj `--all`.

```powershell
.\.venv\Scripts\python.exe -B -m src.main
```

3. **Po zakończeniu** sprawdź komunikaty `Finished TSP_48`, `Finished TSP_76` i `Finished TSP_127`, a potem `git status --short`. Przekaż razem konfigurację, CSV z pomiarami i odpowiadające im najlepsze permutacje. Po przerwaniu serii zbiorczy CSV może być starszy od plików pojedynczych instancji.
4. **Bartek** weryfikuje cykle w Excelu i przygotowuje wykresy. Do wniosków zestawiaj minimum, średnią, rozrzut i czas z tej samej konfiguracji. Najkrótsza pojedyncza trasa i najniższa średnia mogą pochodzić z różnych ustawień.

## Wyniki i Excel

| Plik | Jak go czytać |
| --- | --- |
| [results/raw_csv](results/raw_csv/) / `tsp_<n>.csv` | Jeden wiersz na konfigurację. Separator przecinek, kropka dziesiętna. `parameters` i `param_*` opisują ustawienia, `runs` i `base_seed` serię |
| [tsp_all_results.csv](results/raw_csv/tsp_all_results.csv) | Zawiera te same trzy instancje. Nie doklejaj ich drugi raz do zestawienia |
| [results/best_permutations](results/best_permutations/) / `tsp_<n>_best.csv` | `position` określa kolejność. Każda kolejna kolumna to najlepsza trasa metody ze wszystkich jej ustawień |
| `results/lab3/<zadanie>_tsp_<n>.csv` | Separator średnik, przecinek dziesiętny. Obok znajduje się plik `*_best.csv`. Obydwa zachowaj w tym samym katalogu |

`min`, `mean` i `max` dotyczą kosztów trasy. `std` to odchylenie populacyjne, `mean_time_s` to średni czas jednego wywołania algorytmu w sekundach. Lab 3 podaje `min`, `średnia`, `odch. std` i `czas`. Przy jednej próbie generator pomija ocenę zmienności. Pliki zawierają statystyki zbiorcze bez historii kolejnych iteracji.

### Kontrola B4

W odpowiednim [modelu Solvera](deliverables/excel_templates/) wklej **same wartości** kolumny wybranej metody z `*_best.csv`, pomijając nagłówek i `position`. Każde miasto od 1 do n ma wystąpić dokładnie raz. Do weryfikacji użyj kopii skoroszytu i zostaw formuły odległości. Ostatnia z nich dolicza powrót.

| Model | Gdzie wkleić trasę | Powrót | Suma do porównania z minimum |
| --- | --- | --- | --- |
| TSP 29 | `AF2:AF30` | `AG30` | `AG32` |
| TSP 48 | `AY2:AY49` | `AZ49` | `AZ51` |
| TSP 76 | `CA2:CA77` | `CB77` | `CB79` |
| TSP 127 | `DZ2:DZ128` | `EA128` | `EA130` |

Dla TSP 29 w polskim Excelu powrót to `=INDEKS($B$2:$AD$30;AF30;AF2)`, a suma to `=SUMA(AG2:AG30)`. Porównaj ją z najmniejszym `min` danej metody i instancji. Główny runner zaokrągla koszt do czterech miejsc. Dla `partial_ihc` sprawdź oddzielnie kolumnę `ihc_baseline` dla zera oraz `partial_ihc` dla dodatnich wartości.

### Dwa punkty odniesienia

- **Wykresy** czytają [Najlepsze wyniki.xlsx](deliverables/excel_templates/Najlepsze%20wyniki.xlsx). W arkuszu np. `TSP 48` komórka `F2` musi zawierać `Solver`, a `F3` dodatnią liczbę. Odchylenie to `100 × (min − Solver) / Solver`. Wartość ujemna oznacza krótszą trasę od wyniku Solvera.
- **Lab 3** dla 29 miast liczy `gap_min_pct` względem optimum **2020**. Dla większych instancji podaj konkretny rozmiar i wynik, np. `--size 48 --solver 10738`, po sprawdzeniu wartości w Excelu. Bez `--solver` pole pozostaje puste. Ten argument nie zmienia skoroszytu.

## Praca z kodem i AI

1. Zacznij od `git status -sb`, `git fetch origin` i `git log -3 --oneline origin/main`. Sprawdź lokalne zmiany i [zadania zespołu](#zadania-zespołu). Na czystym `main` aktualizację można pobrać przez `git pull --ff-only origin main`.
2. Sprawdź [model TSP](src/problems/tsp.py), [rejestr metod](src/main.py) i [runner](src/runner/experiment_runner.py). Model udostępnia `n`, `random_solution(seed)` i `evaluate(permutation)`. W Pythonie trasa to permutacja `0..n-1` długości `n`. Powrót uwzględnia funkcja celu. Do CSV z trasami runner dodaje 1 do numeru każdego miasta.
3. Nową metodę podłącz pod tą samą nazwą w `registry` i `preparers` w `build_tsp_handlers`. Funkcja przygotowująca przyjmuje słownik parametrów. Funkcja uruchamiająca przyjmuje `(params, seed)` i zwraca `(permutation, cost)`. Runner sprawdza permutację i ponownie liczy koszt. Przy zmianie nazwy metody sprawdź też Lab 3, YAML, kolumny najlepszych tras i wykresy.
4. Zachowaj angielskie nazwy w `snake_case`, adnotacje typów i lokalny generator losowy. Runner używa `base_seed + numer_próby`, zaczynając od zera. `split_seed` rozdziela losowanie startu i przebieg algorytmu. GA w A2, A3 i B1 dostaje ziarno bezpośrednio, a w B2 i głównym programie dostaje drugie ziarno z `split_seed`.
5. Po zmianie sprawdź TSP 29, powtarzalność trasy i kosztu z tym samym ziarnem oraz zapis CSV i odczyt przez generator. Używaj katalogu tymczasowego do testów. Przed commitem przejrzyj `git diff`, `git diff --check` i `git status --short`. Oddziel zmiany kodu od wyników dużych eksperymentów.

| Zmiana | Pliki do sprawdzenia |
| --- | --- |
| Wczytywanie danych, filtry, zapis raportów | [plot_generator.py](src/visualization/plot_generator.py) |
| Rankingi, zestawienia, mapy i czas | [charts.py](src/visualization/charts.py) |
| Klasyczne wykresy i efekt usprawnień | [classic.py](src/visualization/classic.py) |
| Interfejs raportu offline | [report.html](src/visualization/report.html) jest szablonem. W przeglądarce otwieraj wygenerowany `raport.html` |

## Gdy czegoś brakuje

| Objaw | Co sprawdzić |
| --- | --- |
| Brak GA lub VNS w raporcie | Sprawdź kolumnę `algorithm` w faktycznym CSV. Dodanie metody do kodu lub YAML nie zmienia wcześniejszych pomiarów |
| Brak porównania parametrów | Dla jednej instancji i metody potrzeba co najmniej dwóch wartości badanego parametru przy tych samych pozostałych ustawieniach, liczbie prób i ziarnie |
| Brak wykresu U1 | Użyj pary `nn` i `geometric_nn` z tym samym startem, ziarnem i liczbą prób. Mapa przecięć wymaga stałego startu. Do filtra `--parameter algorithm` nie dopisuj `--algorithm nn`, bo odfiltrujesz drugą metodę |
| Brak wykresu efektu U2 | Dodaj `partial_ihc` z `keep_ratio: 0.0` i dodatnimi wartościami przy identycznym budżecie, ruchu, strategii, ziarnie i liczbie prób. Zwykłe `ihc` z `k` ma inne kryterium stopu |
| Brak map lub komunikat o niezgodnym koszcie | Sprawdź, czy macierz i oba CSV pochodzą z tej samej instancji i serii. Widok porównania tras potrzebuje dwóch poprawnych cykli. Przy stałym starcie U1 może odtworzyć parę i porównać koszty z CSV |
| Brak gapu do Solvera | Sprawdź nazwę arkusza, `F2`, `F3` i ścieżkę. Jeśli `F3` jest formułą, przelicz i zapisz plik w Excelu |
| Raport pomija nowe wyniki | `--all` przegląda katalogi projektu. Dla danych w innym miejscu użyj `--input` i `--report`. Gdy zbiorczy CSV jest starszy, wskaż aktualny plik instancji |

## Opisy usprawnień

### Usprawnienie 1 — NN z usuwaniem przecięć (Szymon)

Celem jest sprawdzenie, czy usunięcie przecięć z trasy najbliższego sąsiada (NN) skraca przejazd.
Metoda `geometric_nn` odtwarza położenia miast na płaszczyźnie z macierzy odległości przez klasyczne
skalowanie wielowymiarowe (MDS). Miasto 1 wyznacza początek układu współrzędnych.
Trasę początkową tworzy NN na podstawie oryginalnych odległości.

Dla przecinających się krawędzi A–B i C–D odwracamy fragment od B do C (ruch 2-opt).
W ten sposób powstają połączenia A–C oraz B–D. Sprawdzamy również powrót z ostatniego miasta
do pierwszego. Po każdym ruchu ponownie przeglądamy cykl. Przyjmujemy tylko ruch skracający
trasę na mapie. Kończymy po usunięciu przecięć. Jeśli nakładających się odcinków nie można
rozdzielić takim ruchem, program zgłasza błąd.

NN i `geometric_nn` porównujemy dla tego samego miasta startowego. Długość obu zamkniętych tras
liczymy z oryginalnej macierzy. Odwzorowanie 2D może zniekształcać odległości, dlatego brak
przecięć na mapie nie gwarantuje lepszego wyniku. Porównujemy również czas wykonania.

### Usprawnienie 2 — IHC z częściowym restartem (pomysł Sylwka)

Wariant `partial_ihc` po każdej zakończonej wspinaczce losuje połączenia do usunięcia
z ostatniego minimum lokalnego. Na cyklu z n miastami chroni `floor(n × keep_ratio)`
krawędzi, uwzględniając także powrót do startu. Losuje kolejność i kierunek fragmentów,
po czym uruchamia wspinaczkę bez ograniczeń na zmiany połączeń. Niektóre usunięte
krawędzie mogą powstać ponownie. Wynikiem jest najlepsza trasa z całego przebiegu.

Przykładowe uruchomienie i weryfikację opisuje [test B5](#test-b5).

Opcja `--move-budget` w B5 uruchamia porównanie dla `keep_ratio` równego 0 (pełny losowy restart),
0,25, 0,5, 0,75 i 0,9. Wszystkie warianty używają `invert2`, strategii `first` oraz tych samych
ziaren i liczby powtórzeń z YAML. Limit obejmuje oceny sąsiadów ze wszystkich wspinaczek
w jednym przebiegu. Ocena trasy startowej każdej wspinaczki nie zużywa tego limitu.
Jeżeli nie doszło do restartu, trzeba zwiększyć limit dla **wszystkich** wariantów danej instancji.
Dotychczasowe `ihc` z parametrem `k` działa jak wcześniej.

Bez tej opcji B5 i główny runner czytają warianty `algorithm: partial_ihc` z YAML
z parametrami `move_budget`, `mode`, `strategy` i `keep_ratio`. W CSV z trasami kolumna
`ihc_baseline` zawiera najlepszą trasę dla zera, a `partial_ihc` dla dodatnich wartości.

## Zadania zespołu

### Marcel / Szymon

- [x] Implementacja `src/operators/crossovers.py`, `src/operators/selections.py`, `src/algorithms/metaheuristics/ga.py`
- [x] Podpięcie do `src/main.py` przez dodanie `run_ga` do `registry` i `identity_prepare` do `preparers` (z użyciem `split_seed`)
- [x] Pierwsza wersja [VNS](src/algorithms/metaheuristics/custom.py)
- [x] [Kod do generowania wykresów](src/visualization/plot_generator.py)

### Szymon

- [x] Opis i implementacja [NN z usuwaniem przecięć](src/algorithms/improvements/improvement_1.py)
- [x] Implementacja [IHC z częściowym restartem według pomysłu Sylwka](src/algorithms/improvements/improvement_2.py)

### Sylwek — konfiguracja eksperymentów i własne usprawnienie (`configs/`)

- [ ] Aktualizacja `configs/tsp_experiments.yaml`. W planie zespołu jest co najmniej 5 parametrów po minimum 4 wartości. Zmieniamy po jednym parametrze względem ustawień bazowych.

1. `population_size` ($N$), np. `50, 100, 150, 200` (przy porównaniach pilnować budżetu $\approx 30\,000$ ocen funkcji celu, np. $N=100, G=300$).
2. `pm`, np. `0.05, 0.2, 0.5, 0.9`.
3. `pc`, np. `0.5, 0.7, 0.9, 1.0`.
4. `selection` / `tournament_size`, np. `tournament (k=2)`, `tournament (k=3)`, `tournament (k=5)`, `roulette (f_max-f+eps)`, `rank (s=1.5)`.
5. `crossover` / `mode` / `elite_size` ($e \in \{0, 1, 2, 5\}$).

- [ ] Zapisanie tabeli wartości bazowych do sprawozdania.
- [ ] Przygotowanie krótkiego opisu i założeń usprawnienia 2 do sprawozdania.

### Paweł

- [ ] Uruchomienie testów kontrolnych na instancji 29 Zad. 2, Zad. 3, Zad. B1
- [ ] Uruchomienie `Lab3.lab3` i `src.main`
- [ ] Zebranie i wypchnięcie do repozytorium aktualnych plików `results/raw_csv/*.csv` oraz `results/best_permutations/*_best.csv`.

### Bartek

- [ ] Weryfikacja najlepszych tras (Zad. B4)
  - Sprawdzenie, czy każda najlepsza trasa z `results/best_permutations/*_best.csv` jest poprawną permutacją `1..n`.
  - Wklejenie tras do modeli Excela (wzór `INDEKS`) i porównanie wyniku z `min` w CSV z uwzględnieniem zaokrąglenia.
  - Porównanie wyników GA z `NN` (wyłapanie ewentualnych błędów typu wynik 3–4× gorszy niż NN).
- [ ] Uzupełnienie szablonu: wpisanie zweryfikowanych wyników i tras (numeracja miast od 1) do [arkusza najlepszych wyników](deliverables/excel_templates/Najlepsze%20wyniki.xlsx)
- [ ] Wykresy do sprawozdania obejmujące zestawienia `min`, `mean`, `std`, `mean_time_s` oraz `gap` do Solvera dla poszczególnych parametrów (np. czy zależność od `pm` jest monotoniczna).
