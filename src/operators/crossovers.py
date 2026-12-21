import random


def validate_parents(parent1: list[int], parent2: list[int]) -> None:
    n = len(parent1)
    if n < 2 or len(parent2) != n:
        raise ValueError("Parents must have the same length and at least 2 elements")

    items = set(parent1)
    if len(items) != n or items != set(parent2):
        raise ValueError("Parents must be permutations of the same elements")


def order_crossover(
    parent1: list[int],
    parent2: list[int],
    rng: random.Random,
) -> list[int]:
    i, j = sorted(rng.sample(range(len(parent1)), 2))
    return order_crossover_at(parent1, parent2, i, j)


def order_crossover_at(
    parent1: list[int],
    parent2: list[int],
    i: int,
    j: int,
) -> list[int]:
    validate_parents(parent1, parent2)
    n = len(parent1)
    if not 0 <= i < j < n:
        raise ValueError("Expected 0 <= i < j < n")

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
    i, j = sorted(rng.sample(range(len(parent1)), 2))
    return partially_mapped_crossover_at(parent1, parent2, i, j)


def partially_mapped_crossover_at(
    parent1: list[int],
    parent2: list[int],
    i: int,
    j: int,
) -> list[int]:
    validate_parents(parent1, parent2)
    n = len(parent1)
    if not 0 <= i < j < n:
        raise ValueError("Expected 0 <= i < j < n")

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


def cycle_crossover(
    parent1: list[int],
    parent2: list[int],
    rng: random.Random | None = None,
) -> list[int]:
    validate_parents(parent1, parent2)
    positions = {item: i for i, item in enumerate(parent1)}
    child = parent2.copy()
    i = 0
    while True:
        child[i] = parent1[i]
        i = positions[parent2[i]]
        if i == 0:
            return child
