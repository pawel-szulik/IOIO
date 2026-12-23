import math
import random
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml
from tqdm import tqdm


def load_experiment_config(config_path: str | Path) -> dict[str, Any]:
    with Path(config_path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def is_valid_permutation(perm: list[int], n: int) -> bool:
    return len(perm) == n and set(perm) == set(range(n))


def to_one_based(perm: list[int]) -> list[int]:
    return [item + 1 for item in perm]


def best_permutation_column(algorithm: str, params: dict[str, Any]) -> str:
    if algorithm == "partial_ihc" and float(params["keep_ratio"]) == 0:
        return "ihc_baseline"
    return algorithm


def random_permutation(n: int, seed: int) -> list[int]:
    rng = random.Random(seed)
    perm = list(range(n))
    rng.shuffle(perm)
    return perm


def format_parameters(parameters: dict[str, Any]) -> str:
    return ", ".join(f"{key}={value}" for key, value in parameters.items())


def run_single_experiment(
    algorithm_name: str,
    prepare_fn: Callable[[dict[str, Any]], dict[str, Any]],
    algorithm_fn: Callable[[dict[str, Any], int], tuple[list[int], float]],
    evaluate_fn: Callable[[list[int]], float],
    parameters: dict[str, Any],
    n: int,
    runs: int,
    base_seed: int,
) -> tuple[dict[str, Any], float, list[int]]:
    if runs <= 0:
        raise ValueError("runs must be positive")

    resolved_parameters = prepare_fn(parameters)

    costs: list[float] = []
    times: list[float] = []
    best_perm: list[int] = []
    best_cost = float("inf")

    for run_idx in tqdm(
        range(runs),
        desc=f"  {algorithm_name} runs",
        unit="run",
        leave=False,
    ):
        seed = base_seed + run_idx
        start_time = time.perf_counter()
        perm, cost = algorithm_fn(resolved_parameters, seed)
        elapsed = time.perf_counter() - start_time

        if not is_valid_permutation(perm, n):
            raise ValueError(f"Invalid permutation returned by {algorithm_name}")

        expected_cost = evaluate_fn(perm)
        if not math.isclose(cost, expected_cost, rel_tol=1e-9, abs_tol=1e-9):
            raise ValueError(
                f"Cost mismatch in {algorithm_name}: returned {cost}, expected {expected_cost}"
            )

        costs.append(cost)
        times.append(elapsed)
        if cost < best_cost:
            best_cost = cost
            best_perm = perm

    summary: dict[str, Any] = {
        "algorithm": algorithm_name,
        "parameters": format_parameters(parameters),
        "runs": runs,
        "base_seed": base_seed,
        "min": round(float(np.min(costs)), 4),
        "mean": round(float(np.mean(costs)), 4),
        "max": round(float(np.max(costs)), 4),
        "std": round(float(np.std(costs)), 4),
        "mean_time_s": round(float(np.mean(times)), 6),
    }
    return summary, best_cost, to_one_based(best_perm)


def run_experiment_set(
    instance_name: str,
    n: int,
    evaluate_fn: Callable[[list[int]], float],
    config_path: str | Path,
    registry: dict[str, Callable[[dict[str, Any], int], tuple[list[int], float]]],
    preparers: dict[str, Callable[[dict[str, Any]], dict[str, Any]]],
    csv_output_path: str | Path,
    best_output_path: str | Path,
) -> pd.DataFrame:
    config = load_experiment_config(config_path)
    global_seed = int(config["base_seed"])
    default_runs = int(config["default_runs"])
    experiments = config["experiments"]

    if not experiments:
        raise ValueError("Experiments list in config cannot be empty")

    rows: list[dict[str, Any]] = []
    best_per_algorithm: dict[str, dict[str, Any]] = {}

    progress = tqdm(experiments, desc=instance_name, unit="exp")
    for exp in progress:
        algorithm_name = str(exp["algorithm"])
        params = exp["params"]
        if not isinstance(params, dict):
            raise TypeError(f"params for '{algorithm_name}' must be a dictionary")
        progress.set_postfix_str(f"{algorithm_name}: {format_parameters(params)}")

        runs = int(exp["runs"]) if "runs" in exp else default_runs
        base_seed = int(exp["base_seed"]) if "base_seed" in exp else global_seed

        if algorithm_name not in registry or algorithm_name not in preparers:
            raise KeyError(f"Algorithm '{algorithm_name}' is not registered")

        summary, exact_best_cost, best_perm_1based = run_single_experiment(
            algorithm_name=algorithm_name,
            prepare_fn=preparers[algorithm_name],
            algorithm_fn=registry[algorithm_name],
            evaluate_fn=evaluate_fn,
            parameters=params,
            n=n,
            runs=runs,
            base_seed=base_seed,
        )
        row: dict[str, Any] = {"instance": instance_name, **summary}
        for param_key, param_val in params.items():
            row[f"param_{param_key}"] = "" if param_val is None else param_val
        rows.append(row)

        column = best_permutation_column(algorithm_name, params)
        if column not in best_per_algorithm or exact_best_cost < float(
            best_per_algorithm[column]["best_cost"]
        ):
            best_per_algorithm[column] = {
                "best_cost": exact_best_cost,
                "parameters": format_parameters(params),
                "permutation_1based": best_perm_1based,
            }

    df = pd.DataFrame(rows).fillna("")
    csv_path = Path(csv_output_path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(csv_path, index=False, sep=",", decimal=".", encoding="utf-8-sig")

    best_columns: dict[str, Any] = {"position": list(range(1, n + 1))}
    for algorithm_name, best_data in best_per_algorithm.items():
        best_columns[algorithm_name] = best_data["permutation_1based"]

    best_df = pd.DataFrame(best_columns)
    best_path = Path(best_output_path)
    best_path.parent.mkdir(parents=True, exist_ok=True)
    best_df.to_csv(best_path, index=False, sep=",", decimal=".", encoding="utf-8-sig")

    return df
