### Marcel / Szymon
- [x] Implementacja `src/operators/crossovers.py`, `src/operators/selections.py`, `src/algorithms/metaheuristics/ga.py`
- [x] Podpięcie do `src/main.py`: dodanie `run_ga` do `registry` i `identity_prepare` do `preparers` (z użyciem `split_seed`)
- [x] Pierwsza wersja innego algorytmu
- [x] [Kod do generowania wykresów](src/visualization/plot_generator.py)

### Szymon
- [x] Opis i implementacja [NN z usuwaniem przecięć](src/algorithms/improvements/improvement_1.py)
- [ ] implementacja usprawnienia Sylwka

### Sylwek — konfiguracja eksperymentów i własne usprawnienie (`configs/`)
- [ ] Aktualizacja `configs/tsp_experiments.yaml` - wymagane jest zbadanie co najmniej 5 parametrów (każdy $\ge 4$ wartości, zmiana po jednym parametrze naraz względem tabeli bazowej):
1. `population_size` ($N$), np. `50, 100, 150, 200` (przy porównaniach pilnować budżetu $\approx 30\,000$ ocen funkcji celu, np. $N=100, G=300$).
2. `p_m`, np. `0.05, 0.2, 0.5, 0.9`.
3. `p_c`, np. `0.5, 0.7, 0.9, 1.0`.
4. `selection_mode` / `tournament_size`, np. `tournament (k=2)`, `tournament (k=3)`, `tournament (k=5)`, `roulette (f_max-f+eps)`, `rank (s=1.5)`.
5. `crossover_mode` / `mutation_mode` / `elite_size` ($e \in \{0, 1, 2, 5\}$).
- [ ] Zapisanie tabeli wartości bazowych do sprawozdania.
- [ ] Spisanie pomysłu na usprawnienia - przygotowanie krótkiego opisu i założeń dla 1 usprawnienia bo Szymon coś ma swojego

### Paweł
- [ ] Uruchomienie testów kontrolnych na instancji 29 Zad. 2, Zad. 3, Zad. B1
- [ ] Odpalenie `lab3` i `src.main`
- [ ] Zebranie i wypchnięcie do repozytorium aktualnych plików `results/raw_csv/*.csv` oraz `results/best_permutations/*_best.csv`.

### Bartek
- [ ] Weryfikacja najlepszych tras (Zad. B4):
  * Sprawdzenie, czy każda najlepsza trasa z `results/best_permutations/*_best.csv` jest poprawną permutacją `1..n`.
  * Wklejenie tras do modeli Excela z Lab 1 (wzór `INDEKS`) i potwierdzenie, że długość z Excela jest identyczna z `min` w CSV.
  * Porównanie wyników GA z `NN` (wyłapanie ewentualnych błędów typu wynik 3–4× gorszy niż NN).
- [ ] Uzupełnienie szablonu: wpisanie zweryfikowanych wyników i tras (numeracja miast od 1) do `Zestawienie najlepszych wyników TSP.xlsx`
- [ ] Wykresy do sprawozdania:** zestawienia `min`, `mean`, `std`, `mean_time_s` oraz `gap` do Solvera dla poszczególnych parametrów (np. czy zależność od `p_m` jest monotoniczna).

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

### Konfiguracja i wykresy

W YAML runner odczytuje klucze `pm`, `pc`, `selection`, `crossover` i `mode`. Ostatni określa ruch mutacji.
Ruletkę z wagami zależnymi od różnicy względem maksimum wybiera `roulette_method: difference`.
Algorytmy mają nazwy `ga`, `vns` i `geometric_nn`. W NN i jego usprawnieniu `start: 0` oznacza miasto 1.

Generator czyta CSV z runnera oraz Lab 3. Przykładowe polecenia uruchamiamy z katalogu głównego w środowisku projektu.

```powershell
python -m uv run python -m src.visualization.plot_generator --input results/raw_csv/tsp_48.csv --algorithm ihc --parameter k
python -m uv run python -m src.visualization.plot_generator --input results/lab3/a3_tsp_29.csv --parameter pm
python -m uv run python -m src.visualization.plot_generator --input results/lab3/b5_tsp_29.csv --parameter algorithm
```

Wykresy trafiają do `results/plots/` w podkatalogu nazwanym według pliku wejściowego.
Generator grupuje konfiguracje według instancji, algorytmu i stałych parametrów.
Odchylenie procentowe wynosi `100 × (min − Solver) / Solver`. Wyniki Solvera pochodzą z komórki
F3 odpowiednich arkuszy w `deliverables/excel_templates/Najlepsze wyniki.xlsx`.
Gdy brakuje wyniku, panel pokazuje informację o braku danych. Dla 29 miast Lab 3 liczy
w CSV odchylenie od optimum 2020, natomiast wykres porównuje wynik z Solverem.
