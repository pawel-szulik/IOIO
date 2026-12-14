import time
from pathlib import Path

import numpy as np
import pandas as pd


def load_distance_matrix(filepath: str | Path) -> np.ndarray:
    df = pd.read_excel(filepath, sheet_name=0, index_col=0)
    df = df.fillna(0.0)
    matrix = df.to_numpy(dtype=float)
    np.fill_diagonal(matrix, 0.0)
    return matrix


def tour_length(tour: list[int], d: np.ndarray) -> float:
    total = 0.0
    n = len(tour)
    for i in range(n):
        current_city = tour[i] - 1
        next_city = tour[(i + 1) % n] - 1
        total += float(d[current_city, next_city])
    return total


# noinspection DuplicatedCode
def nearest_neighbor(d: np.ndarray, start: int = 1) -> list[int]:
    n = d.shape[0]
    visited = [False] * n
    current = start - 1
    visited[current] = True
    tour = [start]

    for _ in range(n - 1):
        nearest_city = -1
        min_dist = float("inf")
        for candidate in range(n):
            if not visited[candidate] and d[current, candidate] < min_dist:
                min_dist = float(d[current, candidate])
                nearest_city = candidate
        if nearest_city == -1:
            break
        visited[nearest_city] = True
        tour.append(nearest_city + 1)
        current = nearest_city

    return tour


def run_multi_start_nn(d: np.ndarray) -> tuple[dict[str, float], list[int]]:
    n = d.shape[0]
    lengths: list[float] = []
    tour_best: list[int] = []
    best_length = float("inf")
    best_start = -1
    worst_length = float("-inf")
    worst_start = -1

    start_time = time.perf_counter()
    for start_city in range(1, n + 1):
        tour = nearest_neighbor(d, start=start_city)
        length = tour_length(tour, d)
        lengths.append(length)
        if length < best_length:
            best_length = length
            tour_best = tour
            best_start = start_city
        if length > worst_length:
            worst_length = length
            worst_start = start_city
    elapsed = time.perf_counter() - start_time

    run_stats: dict[str, float] = {
        "min": float(np.min(lengths)),
        "mean": float(np.mean(lengths)),
        "max": float(np.max(lengths)),
        "time_s": elapsed,
        "best_start": float(best_start),
        "worst_start": float(worst_start),
    }
    return run_stats, tour_best


if __name__ == "__main__":
    data_dir = Path(__file__).resolve().parent

    file_29 = data_dir / "Przykład_TSP_29.xlsx"
    d_29 = load_distance_matrix(file_29)
    tour_29 = nearest_neighbor(d_29, start=1)
    length_29 = tour_length(tour_29, d_29)
    print("Instance 29 (start=1):")
    print("Length:", length_29)
    print("Tour:", tour_29)

    for instance_size in (29, 48, 76, 127):
        if instance_size == 29:
            instance_file = file_29
        else:
            instance_file = data_dir / f"Dane_TSP_{instance_size}.xlsx"

        d_mat = load_distance_matrix(instance_file)
        n = d_mat.shape[0]
        nn_start_1 = nearest_neighbor(d_mat, start=1)
        stats, best_tour = run_multi_start_nn(d_mat)
        print(f"\nInstance {instance_size}:")
        print(f"Tour 1..n:   {tour_length(list(range(1, n + 1)), d_mat):.4f}")
        print(f"NN start=1:  {tour_length(nn_start_1, d_mat):.4f}")
        print(f"Min length:  {stats['min']:.4f} (start={int(stats['best_start'])})")
        print(f"Mean length: {stats['mean']:.4f}")
        print(f"Max length:  {stats['max']:.4f} (start={int(stats['worst_start'])})")
        print(f"Time [s]:    {stats['time_s']:.6f}")
        print(f"Best tour:   {best_tour}")
