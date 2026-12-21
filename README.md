### Marcel / Szymon
- [x] Implementacja `src/operators/crossovers.py`, `src/operators/selections.py`, `src/algorithms/metaheuristics/ga.py`
- [x] Podpięcie do `src/main.py`: dodanie `run_ga` do `registry` i `identity_prepare` do `preparers` (z użyciem `split_seed`)
- [x] Pierwsza wersja innego algorytmu
- [ ] Kod do generowania wykresów

### Szymon
- [ ] opisanie i implementacja wymyślonego usprawnienia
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
