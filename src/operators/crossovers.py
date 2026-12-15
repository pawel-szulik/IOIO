import random


def order_crossover(
    parent1: list[int],
    parent2: list[int],
    rng: random.Random,
) -> list[int]:
    n = len(parent1)
    if n < 2 or len(parent2) != n:
        raise ValueError("Parents must have the same length and at least 2 elements")

    i, j = sorted(rng.sample(range(n), 2))
    child = parent1.copy()
    selected = set(parent1[i : j + 1])
    pos = (j + 1) % n

    for item in parent2[j + 1 :] + parent2[: j + 1]:
        if item not in selected:
            child[pos] = item
            pos = (pos + 1) % n

    return child