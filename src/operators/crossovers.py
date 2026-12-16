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
    validate_parents(parent1, parent2)
    n = len(parent1)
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
    validate_parents(parent1, parent2)
    n = len(parent1)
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


def cycle_crossover(
    parent1: list[int],
    parent2: list[int],
    rng: random.Random,
) -> list[int]:
    validate_parents(parent1, parent2)
    n = len(parent1)
    positions = {item: i for i, item in enumerate(parent1)}
    visited = [False] * n
    child = parent1.copy()
    use_first = rng.choice((True, False))

    for start in range(n):
        if visited[start]:
            continue

        parent = parent1 if use_first else parent2
        i = start
        while not visited[i]:
            visited[i] = True
            child[i] = parent[i]
            i = positions[parent2[i]]

        use_first = not use_first

    return child
