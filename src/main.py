import random
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pandas as pd

from src.algorithms.constructive.nn import nearest_neighbor
from src.algorithms.improvements.improvement_1 import geometric_nn
from src.algorithms.improvements.improvement_2 import partial_ihc
from src.algorithms.metaheuristics.custom import variable_neighborhood_search
from src.algorithms.metaheuristics.ga import genetic_algorithm
from src.algorithms.metaheuristics.ihc import iterated_hill_climbing
from src.algorithms.metaheuristics.sa import (
    estimate_initial_temperature,
    simulated_annealing,
)
from src.algorithms.metaheuristics.ts import tabu_search
from src.problems.tsp import TSPProblem
from src.runner.experiment_runner import run_experiment_set


def split_seed(seed: int) -> tuple[int, int]:
    rng = random.Random(seed)
    return rng.randrange(2**63), rng.randrange(2**63)


def build_tsp_handlers(
    problem: TSPProblem,
    *,
    direct_ga_seed: bool = False,
) -> tuple[
    dict[str, Callable[[dict[str, Any], int], tuple[list[int], float]]],
    dict[str, Callable[[dict[str, Any]], dict[str, Any]]],
]:
    def identity_prepare(params: dict[str, Any]) -> dict[str, Any]:
        return params

    def prepare_sa(params: dict[str, Any]) -> dict[str, Any]:
        if params["t0"] is not None:
            return params
        t0 = estimate_initial_temperature(
            n=problem.n,
            evaluate_fn=problem.evaluate,
            mode=str(params["mode"]),
            samples=100,
            seed=42,
        )
        return {**params, "t0": t0}

    def get_start(params: dict[str, Any], seed: int) -> int:
        start_raw = params.get("start", 0)
        return (
            random.Random(seed).randrange(problem.n)
            if start_raw is None
            else int(start_raw)
        )

    def run_nn(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        tour = nearest_neighbor(problem.distance_matrix, start=get_start(params, seed))
        return tour, problem.evaluate(tour)

    def run_geometric_nn(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        tour = geometric_nn(problem.distance_matrix, start=get_start(params, seed))
        return tour, problem.evaluate(tour)

    def run_ihc(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        _, algo_seed = split_seed(seed)
        return iterated_hill_climbing(
            n=problem.n,
            evaluate_fn=problem.evaluate,
            k=int(params["k"]),
            mode=str(params["mode"]),
            strategy=str(params["strategy"]),
            seed=algo_seed,
        )

    def run_partial_ihc(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        _, algo_seed = split_seed(seed)
        return partial_ihc(
            n=problem.n,
            evaluate_fn=problem.evaluate,
            move_budget=params["move_budget"],
            mode=str(params["mode"]),
            strategy=str(params["strategy"]),
            keep_ratio=float(params["keep_ratio"]),
            seed=algo_seed,
        )

    def run_sa(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        init_seed, algo_seed = split_seed(seed)
        return simulated_annealing(
            problem.random_solution(init_seed),
            problem.evaluate,
            t0=float(params["t0"]),
            alpha=float(params["alpha"]),
            l_steps=int(params["l_steps"]),
            t_min=float(params["t_min"]),
            mode=str(params["mode"]),
            seed=algo_seed,
        )

    def run_ts(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        init_seed, algo_seed = split_seed(seed)
        sample_raw = params["sample_size"]
        sample_size = None if sample_raw is None else int(sample_raw)
        return tabu_search(
            problem.random_solution(init_seed),
            problem.evaluate,
            iterations=int(params["iterations"]),
            tabu_length=int(params["tabu_length"]),
            mode=str(params["mode"]),
            sample_size=sample_size,
            seed=algo_seed,
        )

    def run_ga(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        algo_seed = seed if direct_ga_seed else split_seed(seed)[1]
        return genetic_algorithm(
            n=problem.n,
            evaluate_fn=problem.evaluate,
            population_size=int(params["population_size"]),
            generations=int(params["generations"]),
            selection=str(params["selection"]),
            tournament_size=int(params.get("tournament_size", 3)),
            crossover=str(params["crossover"]),
            pc=float(params["pc"]),
            pm=float(params["pm"]),
            mode=str(params["mode"]),
            elite_size=int(params["elite_size"]),
            seed=algo_seed,
            s=float(params.get("s", 1.7)),
            roulette_method=str(params.get("roulette_method", "inverse")),
        )

    def run_vns(params: dict[str, Any], seed: int) -> tuple[list[int], float]:
        init_seed, algo_seed = split_seed(seed)
        return variable_neighborhood_search(
            problem.random_solution(init_seed),
            problem.evaluate,
            iterations=int(params["iterations"]),
            max_no_improvement=int(params["max_no_improvement"]),
            modes=tuple(params["modes"]),
            shake_steps=int(params["shake_steps"]),
            local_mode=str(params["local_mode"]),
            strategy=str(params["strategy"]),
            seed=algo_seed,
        )

    registry = {
        "nn": run_nn,
        "ihc": run_ihc,
        "partial_ihc": run_partial_ihc,
        "sa": run_sa,
        "ts": run_ts,
        "ga": run_ga,
        "vns": run_vns,
        "geometric_nn": run_geometric_nn,
    }
    preparers = {
        "nn": identity_prepare,
        "ihc": identity_prepare,
        "partial_ihc": identity_prepare,
        "sa": prepare_sa,
        "ts": identity_prepare,
        "ga": identity_prepare,
        "vns": identity_prepare,
        "geometric_nn": identity_prepare,
    }
    return registry, preparers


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
        problem = TSPProblem(filepath)
        registry, preparers = build_tsp_handlers(problem)
        df = run_experiment_set(
            instance_name=instance_name,
            n=problem.n,
            evaluate_fn=problem.evaluate,
            config_path=config_path,
            registry=registry,
            preparers=preparers,
            csv_output_path=raw_csv_dir / f"{instance_name.lower()}.csv",
            best_output_path=best_dir / f"{instance_name.lower()}_best.csv",
        )
        all_results.append(df)
        print(f"Finished {instance_name}")

    combined = pd.concat(all_results, ignore_index=True)
    combined.to_csv(raw_csv_dir / "tsp_all_results.csv", index=False)


if __name__ == "__main__":
    run_tsp()
