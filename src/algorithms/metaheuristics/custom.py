import random
from collections.abc import Callable

from src.algorithms.metaheuristics.ihc import hill_climbing
from src.operators.neighborhoods import random_neighbors


def variable_neighborhood_search(
    solution: list[int],
    evaluate_fn: Callable[[list[int]], float],
    iterations: int,
    max_no_improvement: int,
    modes: tuple[str, ...],
    shake_steps: int,
    local_mode: str,
    strategy: str,
    seed: int,
) -> tuple[list[int], float]:
    if iterations < 1:
        raise ValueError("iterations must be positive")
    if max_no_improvement < 1:
        raise ValueError("max_no_improvement must be positive")
    if shake_steps < 1:
        raise ValueError("shake_steps must be positive")
    if len(modes) < 2 or len(set(modes)) != len(modes):
        raise ValueError("modes must contain at least two distinct neighborhoods")

    valid_modes = ("swap", "insert", "invert2", "adjacent_swap")
    if local_mode not in valid_modes or any(mode not in valid_modes for mode in modes):
        raise ValueError("Unknown neighborhood mode")

    if len(solution) < 2:
        return solution.copy(), evaluate_fn(solution)

    rng = random.Random(seed)
    best, best_cost = hill_climbing(solution, evaluate_fn, local_mode, strategy)
    k = 0
    no_improvement = 0

    for _ in range(iterations):
        candidate = best.copy()
        for _ in range(shake_steps):
            candidate = random_neighbors(candidate, modes[k], rng)

        candidate, cost = hill_climbing(candidate, evaluate_fn, local_mode, strategy)

        if cost < best_cost:
            best = candidate
            best_cost = cost
            k = 0
            no_improvement = 0
        else:
            k = (k + 1) % len(modes)
            no_improvement += 1
            if no_improvement >= max_no_improvement:
                break

    return best, best_cost
