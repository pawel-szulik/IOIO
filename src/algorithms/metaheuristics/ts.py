import random
from collections import deque
from collections.abc import Callable

from operators.neighborhoods import iter_moves


def tabu_search(
    solution: list[int],
    evaluate_fn: Callable[[list[int]], float],
    iterations: int,
    tabu_length: int,
    mode: str,
    sample_size: int | None,
    seed: int,
) -> tuple[list[int], float]:
    if tabu_length < 0:
        raise ValueError("tabu_length must be non-negative")

    rng = random.Random(seed)
    current = solution.copy()
    best_cost = evaluate_fn(current)
    best = current.copy()
    tabu_list = deque(maxlen=tabu_length)

    for _ in range(iterations):
        candidates = list(iter_moves(current, mode))
        if sample_size is not None and sample_size < len(candidates):
            sample = rng.sample(candidates, sample_size)

            best_candidate: list[int] = []
            best_candidate_move: tuple[int, ...] | None = None
            best_candidate_cost = float("inf")

            for move_attr, neigbour in sample:
                cost = evaluate_fn(neigbour)
                is_tabu = move_attr in tabu_list
                if not is_tabu or cost < best_candidate_cost:
                    best_candidate = neigbour
                    best_candidate_move = move_attr
                    best_candidate_cost = cost

            if not best_candidate and best_candidate_move is None:
                continue

            current = best_candidate.copy()
            current_cost = best_candidate_cost
            tabu_list.append(best_candidate_move)

            if current_cost < best_cost:
                best = current.copy()
                best_cost = current_cost

    return best, best_cost
