import time
from pathlib import Path

import numpy as np
import pandas as pd

from src.algorithms.constructive.nn import nearest_neighbor


def load_distance_matrix(filepath: str | Path) -> np.ndarray:
    df = pd.read_excel(filepath, sheet_name=0, index_col=0)
    df = df.dropna(how="all").dropna(axis=1, how="all")
    df = df.fillna(0.0)
    matrix = df.to_numpy(dtype=float)
    np.fill_diagonal(matrix, 0.0)
    return matrix


def tour_length(tour: list[int], d: np.ndarray) -> float:
    total = 0.0
    length = len(tour)
    for i in range(length):
        current_city = tour[i]
        next_city = tour[(i + 1) % length]
        total += float(d[current_city, next_city])
    return total


def to_one_based(tour: list[int]) -> list[int]:
    return [city + 1 for city in tour]


def run_multi_start_nn(d: np.ndarray) -> tuple[dict[str, float], list[int]]:
    length = d.shape[0]
    lengths: list[float] = []
    tour_best: list[int] = []
    best_length = float("inf")
    best_start = -1
    worst_length = float("-inf")
    worst_start = -1

    start_time = time.perf_counter()
    for start_city in range(length):
        tour = nearest_neighbor(d, start=start_city)
        current_length = tour_length(tour, d)
        lengths.append(current_length)
        if current_length < best_length:
            best_length = current_length
            tour_best = tour
            best_start = start_city
        if current_length > worst_length:
            worst_length = current_length
            worst_start = start_city
    elapsed = time.perf_counter() - start_time

    run_stats: dict[str, float] = {
        "min": float(np.min(lengths)),
        "mean": float(np.mean(lengths)),
        "max": float(np.max(lengths)),
        "time_s": elapsed,
        "best_start": float(best_start + 1),
        "worst_start": float(worst_start + 1),
    }
    return run_stats, tour_best


if __name__ == "__main__":
    data_dir = Path(__file__).resolve().parent.parent / "data" / "tsp"

    file_29 = data_dir / "Przykład_TSP_29.xlsx"
    d_29 = load_distance_matrix(file_29)
    tour_29 = nearest_neighbor(d_29, start=0)
    length_29 = tour_length(tour_29, d_29)
    print("Instance 29 (start=1):")
    print("Length:", length_29)
    print("Tour:", to_one_based(tour_29))

    for instance_size in (29, 48, 76, 127):
        if instance_size == 29:
            instance_file = file_29
        else:
            instance_file = data_dir / f"Dane_TSP_{instance_size}.xlsx"

        d_mat = load_distance_matrix(instance_file)
        n = d_mat.shape[0]
        nn_start_0 = nearest_neighbor(d_mat, start=0)
        stats, best_tour = run_multi_start_nn(d_mat)
        print(f"\nInstance {instance_size}:")
        print(f"Tour 1..n:   {tour_length(list(range(n)), d_mat):.4f}")
        print(f"NN start=1:  {tour_length(nn_start_0, d_mat):.4f}")
        print(f"Min length:  {stats['min']:.4f} (start={int(stats['best_start'])})")
        print(f"Mean length: {stats['mean']:.4f}")
        print(f"Max length:  {stats['max']:.4f} (start={int(stats['worst_start'])})")
        print(f"Time [s]:    {stats['time_s']:.6f}")
        print(f"Best tour:   {to_one_based(best_tour)}")
