import json
import random
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml


def load_experiment_config(config_path: str | Path) -> dict[str, Any]:
    with Path(config_path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def is_valid_permutation(perm: list[int], n: int) -> bool:
    return len(perm) == n and set(perm) == set(range(n))


def to_one_based(perm: list[int]) -> list[int]:
    return [item + 1 for item in perm]


def random_permutation(n: int, seed: int) -> list[int]:
    rng = random.Random(seed)
    perm = list(range(n))
    rng.shuffle(perm)
    return perm


def run_single_experiment(
    algorithm_name: str,
    algorith_fn: Callable[[dict[str, Any], int], tuple[list[int], float]],
    parameters: dict[str, Any],
    n: int,
    runs: int,
    base_seed: int,
) -> tuple[dict[str, Any], list[int]]:
    costs: list[float] = []
    times: list[float] = []
    best_perm: list[int] = []
    best_cost = float("inf")

    for run_idx in range(runs):
        seed = base_seed + run_idx
        start_time = time.perf_counter()
        perm, cost = algorith_fn(parameters, seed)
        elapsed = time.perf_counter() - start_time

        if not is_valid_permutation(perm, n):
            raise ValueError(f"Invalid permutation returned by {algorithm_name}")

        costs.append(cost)
        times.append(elapsed)
        if cost < best_cost:
            best_cost = cost
            best_perm = perm

    summary: dict[str, Any] = {
        "algorithm": algorithm_name,
        "params": json.dumps(parameters),
        "runs": runs,
        "base_seed": base_seed,
        "min": float(np.min(costs)),
        "mean": float(np.mean(costs)),
        "max": float(np.max(costs)),
        "std": float(np.std(costs)),
        "mean_time_s": float(np.mean(times)),
    }
    return summary, to_one_based(best_perm)


def run_experiment_set(
    instance_name: str,
    n: int,
    config_path: str | Path,
    registry: dict[str, Callable[[dict[str, Any], int], tuple[list[int], float]]],
    csv_output_path: str | Path,
    best_output_path: str | Path,
) -> pd.DataFrame:
    config = load_experiment_config(config_path)
    global_seed = int(config["base_seed"])
    default_runs = int(config["default_runs"])
    experiments = config["experiments"]

    rows: list[dict[str, Any]] = []
    best_per_algo: dict[str, dict[str, Any]] = {}

    for exp in experiments:
        algo_name = exp["algorithm"]
        params = exp.get("params", {})
        runs = int(exp.get("runs", default_runs))
        base_seed = int(exp.get("base_seed", global_seed))

        if algo_name not in registry:
            raise KeyError(f"Algorithm '{algo_name}' is not registered")

        summary, best_perm_1based = run_single_experiment(
            algorithm_name=algo_name,
            algorith_fn=registry[algo_name],
            parameters=params,
            n=n,
            runs=runs,
            base_seed=base_seed,
        )
        summary["instance"] = instance_name
        rows.append(summary)

        current_min = float(summary["min"])
        if algo_name not in best_per_algo or current_min < float(
            best_per_algo[algo_name]["best_cost"]
        ):
            best_per_algo[algo_name] = {
                "best_cost": current_min,
                "params": params,
                "permutation_1based": best_perm_1based,
            }

    df = pd.DataFrame(rows)
    csv_path = Path(csv_output_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False)

    best_path = Path(best_output_path)
    best_path.parent.mkdir(parents=True, exist_ok=True)
    with best_path.open("w", encoding="utf-8") as f:
        json.dump(best_per_algo, f, indent=2)

    return df
