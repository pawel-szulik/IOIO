import math
import random
from collections.abc import Callable

import numpy as np

from src.operators.neighborhoods import random_neighbors


def estimate_initial_temperature(
    n: int,
    evaluate_fn: Callable[[list[int]], float],
    mode: str,
    samples: int,
    seed: int,
) -> float:
    if samples <= 0:
        raise ValueError("Samples must be positive")

    rng = random.Random(seed)
    deltas: list[float] = []

    for _ in range(samples):
        base = list(range(n))
        rng.shuffle(base)
        candidate = random_neighbors(base, mode, rng)
        diff = evaluate_fn(candidate) - evaluate_fn(base)
        if diff > 0:
            deltas.append(diff)

    if not deltas:
        raise RuntimeError("Failed to estimate T0: no positive deltas found")

    return -float(np.mean(deltas)) / math.log(0.8)


def simulated_annealing(
    solution: list[int],
    evaluate_fn: Callable[[list[int]], float],
    t0: float,
    alpha: float,
    l_steps: int,
    t_min: float,
    mode: str,
    seed: int,
) -> tuple[list[int], float]:
    if t0 <= 0 or t_min <= 0 or not (0.0 < alpha < 1.0):
        raise ValueError("Invalid annealing schedule parameters")
    if l_steps <= 0:
        raise ValueError("l_steps must be positive")

    if len(solution) < 2:
        return solution.copy(), evaluate_fn(solution)

    rng = random.Random(seed)
    current = solution.copy()
    current_cost = evaluate_fn(current)
    best = current.copy()
    best_cost = current_cost
    temperature = t0

    while temperature > t_min:
        for _ in range(l_steps):
            candidate = random_neighbors(current, mode, rng)
            candidate_cost = evaluate_fn(candidate)
            delta = candidate_cost - current_cost

            if delta <= 0 or rng.random() < math.exp(-delta / temperature):
                current = candidate
                current_cost = candidate_cost
                if current_cost < best_cost:
                    best = current.copy()
                    best_cost = current_cost

        temperature *= alpha

    return best, best_cost
