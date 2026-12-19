import time
from pathlib import Path

import numpy as np
from tqdm import tqdm

from src.algorithms.metaheuristics.ihc import hill_climbing, iterated_hill_climbing
from src.algorithms.metaheuristics.sa import (
    estimate_initial_temperature,
    simulated_annealing,
)
from src.algorithms.metaheuristics.ts import tabu_search
from src.main import split_seed
from src.problems.tsp import TSPProblem
from src.runner.experiment_runner import to_one_based


def run_ihc(
    problem: TSPProblem, k: int, mode: str, runs: int
) -> tuple[dict[str, float], list[int]]:
    costs: list[float] = []
    times: list[float] = []
    best_tour: list[int] = []
    best_cost = float("inf")

    for seed in tqdm(range(runs), desc=f"IHC (k={k}, {mode})", unit="run", leave=False):
        start_time = time.perf_counter()
        tour, cost = iterated_hill_climbing(
            n=problem.n,
            evaluate_fn=problem.evaluate,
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
    problem: TSPProblem,
    t0: float,
    alpha: float,
    mode: str,
    runs: int,
) -> tuple[dict[str, float], list[int]]:
    costs: list[float] = []
    times: list[float] = []
    best_tour: list[int] = []
    best_cost = float("inf")

    for seed in tqdm(
        range(runs), desc=f"SA ({mode}, alpha={alpha})", unit="run", leave=False
    ):
        init_seed, algo_seed = split_seed(seed)
        init_tour = problem.random_solution(init_seed)
        start_time = time.perf_counter()
        tour, cost = simulated_annealing(
            init_tour,
            problem.evaluate,
            t0=t0,
            alpha=alpha,
            l_steps=200,
            t_min=0.001,
            mode=mode,
            seed=algo_seed,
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
    problem: TSPProblem,
    tabu_length: int,
    mode: str,
    sample_size: int | None,
    runs: int,
) -> tuple[dict[str, float], list[int]]:
    costs: list[float] = []
    times: list[float] = []
    best_tour: list[int] = []
    best_cost = float("inf")

    for seed in tqdm(
        range(runs), desc=f"TS ({mode}, tabu={tabu_length})", unit="run", leave=False
    ):
        init_seed, algo_seed = split_seed(seed)
        init_tour = problem.random_solution(init_seed)
        start_time = time.perf_counter()
        tour, cost = tabu_search(
            init_tour,
            problem.evaluate,
            iterations=300,
            tabu_length=tabu_length,
            mode=mode,
            sample_size=sample_size,
            seed=algo_seed,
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

    def eval_toy(tour: list[int]) -> float:
        return sum(
            float(toy_matrix[tour[i], tour[(i + 1) % len(tour)]])
            for i in range(len(tour))
        )

    toy_tour, toy_cost = hill_climbing(
        [0, 1, 4, 2, 3],
        eval_toy,
        mode="invert2",
        strategy="first",
    )
    print("Zadanie B0:")
    print("Length:", toy_cost)
    print("Tour:", to_one_based(toy_tour))

    file_29 = data_dir / "Przykład_TSP_29.xlsx"
    problem_29 = TSPProblem(file_29)
    base_29 = problem_29.random_solution(1)
    print("\nZadanie 2.5:")
    for move in ("swap", "insert", "invert2"):
        hc_tour, hc_cost = hill_climbing(
            base_29,
            problem_29.evaluate,
            mode=move,
            strategy="first",
        )
        print(f"HC ({move}): {hc_cost:.2f}")

    print("\nZadanie 3.2:")
    for seed in (1, 2, 3):
        init_seed, algo_seed = split_seed(seed)
        init_29 = problem_29.random_solution(init_seed)
        sa_tour, sa_cost = simulated_annealing(
            init_29,
            problem_29.evaluate,
            t0=580.0,
            alpha=0.99,
            l_steps=200,
            t_min=0.001,
            mode="invert2",
            seed=algo_seed,
        )
        print(f"Seed {seed}: {sa_cost:.2f} | {to_one_based(sa_tour)}")

    for instance_size in (29, 48, 76, 127):
        instance_file = (
            file_29
            if instance_size == 29
            else data_dir / f"Dane_TSP_{instance_size}.xlsx"
        )
        problem = TSPProblem(instance_file)
        sample_size = None if problem.n <= 48 else 300

        print(f"\n=== Instance {instance_size} ===")

        for move in ("swap", "insert", "invert2"):
            stats, best_tour = run_ihc(problem, k=10, mode=move, runs=5)
            print(
                f"IHC (k=10, {move}) -> min: {stats['min']:.2f}, "
                f"mean: {stats['mean']:.2f}, time: {stats['time_s']:.4f}s"
            )
            print(f"  Best tour: {to_one_based(best_tour)}")

        for move in ("swap", "insert", "invert2"):
            t0_est = estimate_initial_temperature(
                n=problem.n,
                evaluate_fn=problem.evaluate,
                mode=move,
                samples=100,
                seed=42,
            )
            for alpha in (0.9, 0.95, 0.99, 0.995):
                stats, best_tour = run_sa(
                    problem, t0=t0_est, alpha=alpha, mode=move, runs=5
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
                    problem,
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
