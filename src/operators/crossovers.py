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

def partially_mapped_crossover(
    parent1: list[int],
    parent2: list[int],
    rng: random.Random,
) -> list[int]:
    n = len(parent1)
    if n < 2 or len(parent2) != n:
        raise ValueError("Parents must have the same length and at least 2 elements")

    i, j = sorted(rng.sample(range(n), 2))
    child = parent2.copy()
    child[i : j + 1] = parent1[i : j + 1]
    mapping = {parent1[k]: parent2[k] for k in range(i, j + 1)}

    for k in range(n):
        if i <= k <= j:
            continue

        item = child[k]
        while item in mapping:
            item = mapping[item]
        child[k] = item

    return child