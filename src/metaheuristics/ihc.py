import random
from collections.abc import Callable

from operators.neighborhoods import iter_neighbors


def hill_climbing(
    solution: list[int],
    evaluate_fn: Callable[[list[int]], float],
    mode: str = "swap",
    strategy: str = "first",
) -> tuple[list[int], float]:
    current = solution.copy()
    current_cost = evaluate_fn(current)

    while True:
        improved = False

        if strategy == "first":
            for neighbor in iter_neighbors(current, mode):
                neighbor_cost = evaluate_fn(neighbor)

                if neighbor_cost < current_cost:
                    current = neighbor
                    current_cost = neighbor_cost
                    improved = True
                    break
        elif strategy == "best":
            best_neighbor = None
            best_neighbor_cost = current_cost
            for neighbor in iter_neighbors(current, mode):
                neighbor_cost = evaluate_fn(neighbor)
                if neighbor_cost < best_neighbor_cost:
                    best_neighbor = neighbor
                    best_neighbor_cost = neighbor_cost
            if best_neighbor is not None:
                current = best_neighbor
                current_cost = best_neighbor_cost
                improved = True
            else:
                raise ValueError(f"Unknown strategy: {strategy}")

        if improved:
            return current, current_cost


def iterated_hill_climbing(
    n: int,
    evaluate_fn: Callable[[list[int]], float],
    k: int = 10,
    mode: str = "invert2",
    strategy: str = "first",
    seed: int | None = None,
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
