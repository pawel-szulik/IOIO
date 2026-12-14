import math
import random
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.algorithms.constructive.nn import nearest_neighbor
from src.algorithms.metaheuristics.ihc import iterated_hill_climbing
from src.algorithms.metaheuristics.sa import simulated_annealing
from src.algorithms.metaheuristics.ts import tabu_search
from src.operators.neighborhoods import random_neighbors
from src.runner.experiment_runner import random_permutation, run_experiment_set


def load_distance_matrix(filepath: str | Path) -> np.ndarray:
    df = pd.read_excel(filepath, sheet_name=0, index_col=0)
    df = df.dropna(how="all").dropna(axis=1, how="all")
    df = df.fillna(0.0)
    matrix = df.to_numpy(dtype=float)
    np.fill_diagonal(matrix, 0.0)
    return matrix


def tour_length(tour: list[int], d: np.ndarray) -> float:
    total = 0.0
    n = len(tour)
    for i in range(n):
        total += float(d[tour[i], tour[(i + 1) % n]])
    return total


def estimate_t0(n: int, evaluate_fn: Callable[[list[int]], float], mode: str) -> float:
    rng = random.Random(42)
    deltas: list[float] = []
    for _ in range(100):
        base = random_permutation(n, rng.randrange(10_000))
        candidate = random_neighbors(base, mode, rng)
        diff = evaluate_fn(candidate) - evaluate_fn(base)
        if diff > 0:
            deltas.append(diff)
    if not deltas:
        raise RuntimeError("Failed to estimate T0: no positive deltas found")
    return -float(np.mean(deltas)) / math.log(0.8)


def build_tsp_registry(
    d: np.ndarray,
) -> dict[str, Callable[[dict[str, Any], int], tuple[list[int], float]]]:
    n = d.shape[0]
    eval_fn = lambda tour: tour_length(tour, d)

    def run_nn(params: dict[str, Any], _seed: int) -> tuple[list[int], float]:
        start = int(params["start"])
        tour = nearest_neighbor(d, start=start)
        return tour, eval_fn(tour)

    def run_ihc(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        return iterated_hill_climbing(
            n=n,
            evaluate_fn=eval_fn,
            k=int(params["k"]),
            mode=str(params["mode"]),
            strategy=str(params["strategy"]),
            seed=seed,
        )

    def run_sa(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        mode = str(params["mode"])
        t0_raw = params["t0"]
        t0 = estimate_t0(n, eval_fn, mode=mode) if t0_raw is None else float(t0_raw)
        return simulated_annealing(
            random_permutation(n, seed),
            eval_fn,
            t0=t0,
            alpha=float(params["alpha"]),
            l_steps=int(params["l_steps"]),
            t_min=float(params["t_min"]),
            mode=mode,
            seed=seed,
        )

    def run_ts(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        sample_raw = params["sample_size"]
        sample_size = None if sample_raw is None else int(sample_raw)
        return tabu_search(
            random_permutation(n, seed),
            eval_fn,
            iterations=int(params["iterations"]),
            tabu_length=int(params["tabu_length"]),
            mode=str(params["mode"]),
            sample_size=sample_size,
            seed=seed,
        )

    return {
        "nn": run_nn,
        "ihc": run_ihc,
        "sa": run_sa,
        "ts": run_ts,
    }


def run_tsp() -> None:
    root = Path(__file__).resolve().parent.parent
    config_path = root / "configs" / "tsp_experiments.yaml"
    data_dir = root / "data" / "tsp"
    raw_csv_dir = root / "results" / "raw_csv"
    best_dir = root / "results" / "best_permutations"

    instances = [
        ("TSP_48", data_dir / "Dane_TSP_48.xlsx"),
        ("TSP_76", data_dir / "Dane_TSP_76.xlsx"),
        ("TSP_127", data_dir / "Dane_TSP_127.xlsx"),
    ]

    all_results: list[pd.DataFrame] = []

    for instance_name, filepath in instances:
        d = load_distance_matrix(filepath)
        registry = build_tsp_registry(d)
        df = run_experiment_set(
            instance_name=instance_name,
            n=d.shape[0],
            config_path=config_path,
            registry=registry,
            csv_output_path=raw_csv_dir / f"{instance_name.lower()}.csv",
            best_output_path=best_dir / f"{instance_name.lower()}_best.json",
        )
        all_results.append(df)
        print(f"Finished {instance_name}")

    combined = pd.concat(all_results, ignore_index=True)
    combined.to_csv(raw_csv_dir / "tsp_all_results.csv", index=False)


if __name__ == "__main__":
    run_tsp()
