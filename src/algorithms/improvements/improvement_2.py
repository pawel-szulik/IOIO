import random
from collections.abc import Callable
from warnings import warn

from src.algorithms.metaheuristics.ihc import hill_climbing_with_budget


def partial_restart(
    tour: list[int],
    keep_ratio: float,
    rng: random.Random,
) -> list[int]:
    if not 0.0 <= keep_ratio <= 1.0:
        raise ValueError("keep_ratio must be between 0 and 1")

    n = len(tour)
    kept = int(n * keep_ratio)
    if kept == 0:
        initial = list(range(n))
        rng.shuffle(initial)
        return initial
    if kept == n:
        return tour.copy()

    # A cut at i removes the edge entering tour[i], including the return at i = 0.
    cuts = sorted(rng.sample(range(n), n - kept))
    fragments = [tour[i:j] for i, j in zip(cuts, cuts[1:])]
    fragments.append(tour[cuts[-1] :] + tour[: cuts[0]])

    rng.shuffle(fragments)
    initial = []
    for fragment in fragments:
        if rng.random() < 0.5:
            fragment.reverse()
        initial.extend(fragment)

    return initial


def partial_ihc(
    n: int,
    evaluate_fn: Callable[[list[int]], float],
    move_budget: int,
    mode: str,
    strategy: str,
    keep_ratio: float,
    seed: int,
) -> tuple[list[int], float]:
    if n < 3:
        raise ValueError("A TSP cycle requires at least 3 cities")
    if type(move_budget) is not int or move_budget < 1:
        raise ValueError("move_budget must be a positive integer")
    if not 0.0 <= keep_ratio <= 1.0:
        raise ValueError("keep_ratio must be between 0 and 1")

    rng = random.Random(seed)
    initial = list(range(n))
    rng.shuffle(initial)
    remaining = move_budget
    best_solution = []
    best_cost = float("inf")

    while remaining > 0:
        candidate, cost, moves = hill_climbing_with_budget(
            initial, evaluate_fn, mode, strategy, remaining
        )
        if cost < best_cost:
            best_solution = candidate
            best_cost = cost

        remaining -= moves
        if remaining > 0:
            # Restart from the most recent local minimum, not the global best.
            initial = partial_restart(candidate, keep_ratio, rng)
        elif moves == move_budget:
            warn("No IHC restart reached. Increase move_budget to compare keep_ratio.")

    return best_solution, best_cost
