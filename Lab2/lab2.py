import math
import random
import time
from pathlib import Path

import numpy as np
import pandas as pd

from operators.neighborhoods import random_neighbors
from src.algorithms.metaheuristics.ihc import hill_climbing, iterated_hill_climbing
from src.algorithms.metaheuristics.sa import simulated_annealing
from src.algorithms.metaheuristics.ts import tabu_search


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


def random_tour(n: int, rng: random.Random) -> list[int]:
    tour = list(range(n))
    rng.shuffle(tour)
    return tour


def estimate_t0(n: int, d: np.ndarray, mode: str = "invert2") -> float:
    rng = random.Random(42)
    deltas = []
    for _ in range(100):
        s = random_tour(n, rng)
        s_new = random_neighbors(s, mode, rng)
        diff = tour_length(s_new, d) - tour_length(s, d)
        if diff > 0:
            deltas.append(diff)
    if not deltas:
        return 100.0
    return -float(np.mean(deltas)) / math.log(0.8)


def run_ihc(
    d: np.ndarray, k: int, mode: str, runs: int = 5
) -> tuple[dict[str, float], list[int]]:
    n = d.shape[0]
    costs = []
    times = []
    best_tour: list[int] = []
    best_cost = float("inf")

    for seed in range(runs):
        start_time = time.perf_counter()
        tour, cost = iterated_hill_climbing(
            n=n,
            evaluate_fn=lambda t: tour_length(t, d),
            k=k,
            mode=mode,
            strategy="first",
            seed=seed,
        )
        times.append(time.perf_counter() - start_time)
        costs.append(cost)
        if cost < best_cost:
            best_cost = cost
            best_tour = tour

    stats = {
        "min": float(np.min(costs)),
        "mean": float(np.mean(costs)),
        "time_s": float(np.mean(times)),
    }
    return stats, best_tour


def run_sa(
    d: np.ndarray,
    t0: float,
    alpha: float,
    mode: str,
    runs: int = 5,
) -> tuple[dict[str, float], list[int]]:
    n = d.shape[0]
    costs = []
    times = []
    best_tour: list[int] = []
    best_cost = float("inf")

    for seed in range(runs):
        init_tour = random_tour(n, random.Random(seed))
        start_time = time.perf_counter()
        tour, cost = simulated_annealing(
            init_tour,
            lambda t: tour_length(t, d),
            t0=t0,
            alpha=alpha,
            l_steps=200,
            t_min=0.001,
            mode=mode,
            seed=seed,
        )
        times.append(time.perf_counter() - start_time)
        costs.append(cost)
        if cost < best_cost:
            best_cost = cost
            best_tour = tour

    stats = {
        "min": float(np.min(costs)),
        "mean": float(np.mean(costs)),
        "time_s": float(np.mean(times)),
    }
    return stats, best_tour


def run_ts(
    d: np.ndarray,
    tabu_length: int,
    mode: str,
    sample_size: int | None,
    runs: int = 5,
) -> tuple[dict[str, float], list[int]]:
    n = d.shape[0]
    costs = []
    times = []
    best_tour: list[int] = []
    best_cost = float("inf")

    for seed in range(runs):
        init_tour = random_tour(n, random.Random(seed))
        start_time = time.perf_counter()
        tour, cost = tabu_search(
            init_tour,
            lambda t: tour_length(t, d),
            iterations=300,
            tabu_length=tabu_length,
            mode=mode,
            sample_size=sample_size,
            seed=seed,
        )
        times.append(time.perf_counter() - start_time)
        costs.append(cost)
        if cost < best_cost:
            best_cost = cost
            best_tour = tour

    stats = {
        "min": float(np.min(costs)),
        "mean": float(np.mean(costs)),
        "time_s": float(np.mean(times)),
    }
    return stats, best_tour


if __name__ == "__main__":
    data_dir = Path(__file__).resolve().parent.parent / "data" / "tsp"

    toy_matrix = np.array(
        [
            [0, 107, 241, 190, 124],
            [107, 0, 148, 137, 88],
            [241, 148, 0, 374, 171],
            [190, 137, 374, 0, 202],
            [124, 88, 171, 202, 0],
        ],
        dtype=float,
    )
    toy_tour, toy_cost = hill_climbing(
        [0, 1, 4, 2, 3],
        lambda t: tour_length(t, toy_matrix),
        mode="invert2",
        strategy="first",
    )
    print("Task B0 (5 cities):")
    print("Length:", toy_cost)
    print("Tour:", to_one_based(toy_tour))

    file_29 = data_dir / "Przykład_TSP_29.xlsx"
    d_29 = load_distance_matrix(file_29)
    base_29 = random_tour(d_29.shape[0], random.Random(1))
    print("\nTask 2.5 (Instance 29, same start):")
    for move in ("swap", "insert", "invert2"):
        hc_tour, hc_cost = hill_climbing(
            base_29,
            lambda t: tour_length(t, d_29),
            mode=move,
            strategy="first",
        )
        print(f"HC ({move}): {hc_cost:.2f}")

    print("\nTask 3.2 (Instance 29, SA fixed T0=580):")
    for seed in (1, 2, 3):
        init_29 = random_tour(d_29.shape[0], random.Random(seed))
        sa_tour, sa_cost = simulated_annealing(
            init_29,
            lambda t: tour_length(t, d_29),
            t0=580.0,
            alpha=0.99,
            l_steps=200,
            t_min=0.001,
            mode="invert2",
            seed=seed,
        )
        print(f"Seed {seed}: {sa_cost:.2f} | {to_one_based(sa_tour)}")

    for instance_size in (29, 48, 76, 127):
        if instance_size == 29:
            instance_file = file_29
        else:
            instance_file = data_dir / f"Dane_TSP_{instance_size}.xlsx"

        d_mat = load_distance_matrix(instance_file)
        n = d_mat.shape[0]
        sample_size = None if n <= 48 else 300

        print(f"\n=== Instance {instance_size} ===")

        for move in ("swap", "insert", "invert2"):
            stats, best_tour = run_ihc(d_mat, k=10, mode=move, runs=5)
            print(
                f"IHC (k=10, {move}) -> min: {stats['min']:.2f}, "
                f"mean: {stats['mean']:.2f}, time: {stats['time_s']:.4f}s"
            )
            print(f"  Best tour: {to_one_based(best_tour)}")

        for move in ("swap", "insert", "invert2"):
            t0_est = estimate_t0(n, d_mat, mode=move)
            for alpha in (0.9, 0.95, 0.99, 0.995):
                stats, best_tour = run_sa(
                    d_mat, t0=t0_est, alpha=alpha, mode=move, runs=5
                )
                print(
                    f"SA ({move}, alpha={alpha}) -> min: {stats['min']:.2f}, "
                    f"mean: {stats['mean']:.2f}, time: {stats['time_s']:.4f}s"
                )
                if alpha == 0.99:
                    print(f"  Best tour: {to_one_based(best_tour)}")

        for move in ("swap", "insert", "invert2"):
            for tabu_len in (5, 10, 20, 50):
                stats, best_tour = run_ts(
                    d_mat,
                    tabu_length=tabu_len,
                    mode=move,
                    sample_size=sample_size,
                    runs=5,
                )
                print(
                    f"TS ({move}, tabu={tabu_len}) -> min: {stats['min']:.2f}, "
                    f"mean: {stats['mean']:.2f}, time: {stats['time_s']:.4f}s"
                )
                if tabu_len == 20:
                    print(f"  Best tour: {to_one_based(best_tour)}")
