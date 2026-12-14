# IOIO

Sylwek: konfiguracja siatki eksperymentów

- Uzupełnić plik `configs/tsp_experiments.yaml`:Zapewnić komplet wymaganych pól w każdym wpisie (brak jakiegokolwiek
  klucza zatrzyma program). Uwzględnić wszystkie 3 algorytmy (ihc, sa, ts), każdy z wszystkimi typami ruchów oraz min. 5
  parametrów × min. 4 wartości

Paweł: uruchomienie eksperymentów i zebranie wyników

- Uruchomić `Lab2/lab2.py` Zapisać z konsoli wyniki do sprawozdania
- Uruchomić główny benchmark dla instancji 48, 76, 127 (`main.py`)
    - Sprawdzić, czy wygenerowały się pliki:
        - results/raw_csv/tsp_48.csv, tsp_76.csv, tsp_127.csv oraz zbiorczy results/raw_csv/tsp_all_results.csv
        - results/best_permutations/tsp_48_best.csv, tsp_76_best.csv, tsp_127_best.csv

Bartek: weryfikacja w Excelu

- Skopiować arkusze Lab1/Model_Solver_TSP_48.xlsx, Model_Solver_TSP_76.xlsx oraz Model_Solver_TSP_127.xlsx do folderu
  deliverables/excel_templates/
- Otworzyć results/best_permutations/tsp_48_best.csv, tsp_76_best.csv i tsp_127_best.csv — dla każdego algorytmu (nn,
  ihc, sa, ts) skopiować całą kolumnę z gotową permutacją do odpowiedniego arkusza Excela.
- Potwierdzić, że długość wyliczona przez formułę w Excelu jest identyczna z wartością min w results/raw_csv/tsp_*.csv i
  że żadne miasto się nie powtarza.

Szymon: napisać kod

- tyle ile sobie życzysz, ale nie na main`a dopóki Paweł nie skończy, bo będziemy mieli niepotrzebne wyniki