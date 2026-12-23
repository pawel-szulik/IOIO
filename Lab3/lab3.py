import argparse
import math
from pathlib import Path
from typing import Any

import pandas as pd

from Lab1.lab1 import tour_length
from src.algorithms.constructive.nn import nearest_neighbor
from src.main import build_tsp_handlers
from src.problems.tsp import TSPProblem
from src.runner.experiment_runner import (
    best_permutation_column,
    format_parameters,
    load_experiment_config,
    run_single_experiment,
)

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "configs" / "tsp_experiments.yaml"
BASE = {
    "population_size": 100,
    "generations": 300,
    "selection": "tournament",
    "tournament_size": 3,
    "crossover": "ox",
    "pc": 0.9,
    "pm": 0.2,
    "mode": "invert2",
    "elite_size": 2,
}


def build_ga_cases(task: str) -> list[tuple[str, Any, dict[str, Any]]]:
    if task == "a2":
        return [("base", "-", BASE)]
    if task == "a3":
        return [("pm", pm, {**BASE, "pm": pm}) for pm in (0.05, 0.2, 0.5, 0.9)]
    if task != "b1":
        raise ValueError(f"Unknown GA task: {task}")

    cases = []
    for key, values in (
        ("tournament_size", (2, 3, 5)),
        ("crossover", ("ox", "pmx", "cx")),
        ("mode", ("swap", "insert", "invert2")),
        ("elite_size", (0, 2)),
    ):
        for value in values:
            cases.append((key, value, {**BASE, key: value}))
    for method in ("inverse", "difference"):
        params = {**BASE, "selection": "roulette", "roulette_method": method}
        cases.append(("roulette_method", method, params))
    for s in (1.0, 1.3, 1.7, 2.0):
        cases.append(("s", s, {**BASE, "selection": "rank", "s": s}))

    return cases


def build_cases(
    task: str,
    config_path: Path = CONFIG,
    move_budget: int | None = None,
) -> list[tuple[str, str, Any, dict[str, Any], int, int]]:
    if task in ("a2", "a3", "b1"):
        runs = 1 if task == "a2" else 10
        return [
            ("ga", key, value, params, runs, 1)
            for key, value, params in build_ga_cases(task)
        ]

    config = load_experiment_config(config_path)
    cases = []
    if task == "b5":
        cases = [
            ("nn", "start", 1, {"start": 0}, 1, 1),
            ("geometric_nn", "start", 1, {"start": 0}, 1, 1),
        ]
    elif task != "b2":
        raise ValueError(f"Unknown task: {task}")

    if task == "b5" and move_budget is not None:
        runs = int(config["default_runs"])
        seed = int(config["base_seed"])
        for ratio in (0.0, 0.25, 0.5, 0.75, 0.9):
            params = {
                "move_budget": move_budget,
                "mode": "invert2",
                "strategy": "first",
                "keep_ratio": ratio,
            }
            cases.append(("partial_ihc", "keep_ratio", ratio, params, runs, seed))

    names = ("ga",) if task == "b2" else ("vns", "partial_ihc")
    for idx, experiment in enumerate(config["experiments"], start=1):
        name = experiment["algorithm"]
        if name not in names:
            continue
        if name == "partial_ihc" and move_budget is not None:
            continue
        params = experiment["params"]
        runs = int(experiment.get("runs", config["default_runs"]))
        seed = int(experiment.get("base_seed", config["base_seed"]))
        if name == "partial_ihc":
            cases.append((name, "keep_ratio", params["keep_ratio"], params, runs, seed))
        else:
            cases.append((name, "experiment", idx, params, runs, seed))

    if not cases:
        raise ValueError(f"B2 wymaga wpisów 'algorithm: ga' w pliku {config_path}")
    if task == "b5" and len(cases) == 2:
        print(
            "Brak konfiguracji VNS i partial_ihc w YAML. Porównuję NN i geometric_nn."
        )

    return cases


def run_task(
    task: str,
    problem: TSPProblem,
    output: Path,
    solver: float | None = None,
    config_path: Path = CONFIG,
    move_budget: int | None = None,
) -> None:
    cases = build_cases(task, config_path, move_budget)
    registry, preparers = build_tsp_handlers(problem, direct_ga_seed=task != "b2")
    reference = 2020.0 if problem.n == 29 else solver
    rows = []
    routes = {}
    best = {}
    cache = {}
    nn_cost = problem.evaluate(nearest_neighbor(problem.distance_matrix, start=0))

    for name, key, value, params, runs, seed in cases:
        # The same baseline belongs to several one-parameter comparisons.
        case = (name, runs, seed, format_parameters(params))
        if case not in cache:
            cache[case] = run_single_experiment(
                name,
                preparers[name],
                registry[name],
                problem.evaluate,
                params,
                problem.n,
                runs,
                seed,
            )
        stats, cost, route = cache[case]
        if sorted(route) != list(range(1, problem.n + 1)):
            raise ValueError(f"Invalid route for {name}")
        tour = [city - 1 for city in route]
        if not math.isclose(tour_length(tour, problem.distance_matrix), cost):
            raise ValueError(f"Incorrect closed tour cost for {name}")

        column = best_permutation_column(name, params)
        if column not in best or cost < best[column]:
            routes[column] = route
            best[column] = cost

        gap = None if reference is None else 100 * (cost - reference) / reference
        rows.append(
            {
                "instancja": problem.n,
                "algorytm": name,
                "parametr": key,
                "wartość": value,
                "min": cost,
                "średnia": stats["mean"],
                "odch. std": stats["std"],
                "czas": stats["mean_time_s"],
                "gap_min_pct": gap,
                "odniesienie": reference,
                "nn_start_1": nn_cost,
                "runs": runs,
                "base_seed": seed,
                "parameters": stats["parameters"],
            }
        )
        print(f"{name} | {key}={value} | min={cost:g} | mean={stats['mean']:g}")

    output.mkdir(parents=True, exist_ok=True)
    prefix = f"{task}_tsp_{problem.n}"
    csv_options = {"index": False, "sep": ";", "decimal": ",", "encoding": "utf-8-sig"}
    pd.DataFrame(rows).to_csv(output / f"{prefix}.csv", **csv_options)
    positions = list(range(1, problem.n + 1))
    pd.DataFrame({"position": positions, **routes}).to_csv(
        output / f"{prefix}_best.csv", **csv_options
    )
    print("Zapisano:", output / f"{prefix}.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "task",
        nargs="?",
        default="a2",
        choices=("a2", "a3", "b1", "b2", "b5"),
    )
    parser.add_argument("--size", type=int, choices=(29, 48, 76, 127))
    parser.add_argument("--solver", type=float)
    parser.add_argument("--move-budget", type=int)
    parser.add_argument("--config", type=Path, default=CONFIG)
    parser.add_argument("--output", type=Path, default=ROOT / "results" / "lab3")
    args = parser.parse_args()
    if args.move_budget is not None and (args.task != "b5" or args.move_budget < 1):
        parser.error("--move-budget wymaga zadania b5 i dodatniego limitu ocen ruchów")

    if args.task == "b2":
        if args.size == 29:
            parser.error("B2 wymaga instancji 48, 76 lub 127")
        sizes = [args.size] if args.size else [48, 76, 127]
    elif args.task == "b5":
        sizes = [args.size or 29]
    else:
        if args.size not in (None, 29):
            parser.error("To zadanie dotyczy instancji 29")
        sizes = [29]

    if args.solver is not None and (
        args.size not in (48, 76, 127)
        or not math.isfinite(args.solver)
        or args.solver <= 0
    ):
        parser.error("Podaj --size 48, 76 lub 127 oraz dodatni wynik Solvera")

    for n in sizes:
        filename = "Przykład_TSP_29.xlsx" if n == 29 else f"Dane_TSP_{n}.xlsx"
        instance = TSPProblem(ROOT / "data" / "tsp" / filename)
        try:
            run_task(
                args.task,
                instance,
                args.output,
                args.solver,
                args.config,
                args.move_budget,
            )
        except (ValueError, KeyError) as exc:
            parser.error(str(exc))
