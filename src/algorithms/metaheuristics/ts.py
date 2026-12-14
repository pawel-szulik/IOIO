import random
from collections import deque
from collections.abc import Callable

from src.operators.neighborhoods import sample_moves


def tabu_search(
    solution: list[int],
    evaluate_fn: Callable[[list[int]], float],
    iterations: int,
    tabu_length: int,
    mode: str,
    sample_size: int | None,
    seed: int,
) -> tuple[list[int], float]:
    if iterations <= 0:
        raise ValueError("iterations must be positive")
    if tabu_length < 0:
        raise ValueError("tabu_length must be non-negative")
    if sample_size is not None and sample_size <= 0:
        raise ValueError("sample_size must be positive")

    rng = random.Random(seed)
    current = solution.copy()
    best_cost = evaluate_fn(current)
    best = current.copy()
    tabu_list: deque[tuple[int, ...]] = deque(maxlen=tabu_length)

    for _ in range(iterations):
        best_choice: tuple[tuple[int, ...], list[int]] | None = None
        best_choice_cost = float("inf")

        fallback_choice: tuple[tuple[int, ...], list[int]] | None = None
        fallback_age = len(tabu_list)
        fallback_cost = float("inf")

        for move_attr, neighbor in sample_moves(current, mode, sample_size, rng):
            cost = evaluate_fn(neighbor)
            if move_attr not in tabu_list or cost < best_cost:
                if cost < best_choice_cost:
                    best_choice = (move_attr, neighbor)
                    best_choice_cost = cost
            elif best_choice is None:
                age = tabu_list.index(move_attr)
                if age < fallback_age or (age == fallback_age and cost < fallback_cost):
                    fallback_choice = (move_attr, neighbor)
                    fallback_age = age
                    fallback_cost = cost

        if best_choice is not None:
            chosen_move, chosen_neighbor = best_choice
            chosen_cost = best_choice_cost
        elif fallback_choice is not None:
            chosen_move, chosen_neighbor = fallback_choice
            chosen_cost = fallback_cost
            tabu_list.remove(chosen_move)
        else:
            break

        current = chosen_neighbor
        tabu_list.append(chosen_move)

        if chosen_cost < best_cost:
            best = current.copy()
            best_cost = chosen_cost

    return best, best_cost
