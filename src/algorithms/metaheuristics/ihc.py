import random
from collections.abc import Callable

from src.operators.neighborhoods import iter_neighbors


def hill_climbing(
    solution: list[int],
    evaluate_fn: Callable[[list[int]], float],
    mode: str,
    strategy: str,
) -> tuple[list[int], float]:
    best, cost, _ = hill_climbing_with_budget(
        solution, evaluate_fn, mode, strategy, None
    )
    return best, cost


def hill_climbing_with_budget(
    solution: list[int],
    evaluate_fn: Callable[[list[int]], float],
    mode: str,
    strategy: str,
    move_budget: int | None,
) -> tuple[list[int], float, int]:
    if strategy not in ("first", "best"):
        raise ValueError(f"Unknown strategy: {strategy}")

    current = solution.copy()
    current_cost = evaluate_fn(current)
    moves = 0

    while move_budget is None or moves < move_budget:
        best_neighbor = None
        best_neighbor_cost = current_cost
        for neighbor in iter_neighbors(current, mode):
            neighbor_cost = evaluate_fn(neighbor)
            moves += 1
            if neighbor_cost < best_neighbor_cost:
                best_neighbor = neighbor
                best_neighbor_cost = neighbor_cost
                if strategy == "first":
                    break
            if moves == move_budget:
                break

        if best_neighbor is None:
            break
        current = best_neighbor
        current_cost = best_neighbor_cost

    return current, current_cost, moves


def iterated_hill_climbing(
    n: int,
    evaluate_fn: Callable[[list[int]], float],
    k: int,
    mode: str,
    strategy: str,
    seed: int,
) -> tuple[list[int], float]:
    if k < 1:
        raise ValueError("k must be greater than 0")

    rng = random.Random(seed)

    best_solution = []
    best_cost: float = float("inf")

    for _ in range(k):
        initial = list(range(n))
        rng.shuffle(initial)

        candidate, candidate_cost = hill_climbing(initial, evaluate_fn, mode, strategy)

        if candidate_cost < best_cost:
            best_solution = candidate
            best_cost = candidate_cost

    return best_solution, best_cost
