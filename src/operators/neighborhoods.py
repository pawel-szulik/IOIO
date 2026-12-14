import random
from collections.abc import Iterator


def iter_moves(
    solution: list[int], mode: str
) -> Iterator[tuple[tuple[int, ...], list[int]]]:
    n = len(solution)

    if mode == "swap":
        # zamiana dwóch elementów
        for i in range(n - 1):
            for j in range(i + 1, n):
                neighbor = solution.copy()
                neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
                yield (i, j), neighbor
    elif mode == "insert":
        # wstawienie na określoną pozycję i przesunięcie pozostałych elementów
        for i in range(n):
            for j in range(n):
                if i == j or j == i - 1:
                    continue
                neighbor = solution.copy()
                item = neighbor.pop(i)
                neighbor.insert(j, item)
                yield (min(i, j), max(i, j)), neighbor
    elif mode == "invert2":
        # odwrócenie kolejności elementów od i do j
        for i in range(n - 1):
            for j in range(i + 1, n):
                neighbor = solution.copy()
                neighbor[i : j + 1] = reversed(neighbor[i : j + 1])
                yield (i, j), neighbor
    elif mode == "adjacent_swap":
        # zamiana tylko dwóch sąsiednich elementów
        for i in range(n - 1):
            neighbor = solution.copy()
            neighbor[i], neighbor[i + 1] = neighbor[i + 1], neighbor[i]
            yield (i, i + 1), neighbor
    elif mode == "invert3":
        # usunięcie trzech krawędzi i łączenie pozostałych elementów, dopóki nie da się ulepszyć
        # k, i, j - indeksy cięcia
        for i in range(n - 2):
            for j in range(i + 1, n):
                for k in range(j + 1, n + 1):
                    prefix = solution[:i]  # początek permutacji - nie ruszamy
                    seg1 = solution[i:j]
                    seg2 = solution[j:k]
                    suffix = solution[k:]  # koniec permutacji - nie ruszamy

                    yield (i, j, k, 0), prefix + seg2 + seg1 + suffix
                    if j - i >= 2:
                        yield (i, j, k, 1), prefix + seg2 + seg1[::-1] + suffix
                    if k - j >= 2:
                        yield (i, j, k, 2), prefix + seg2[::-1] + seg1 + suffix
                    if j - i >= 2 and k - j >= 2:
                        yield (i, j, k, 3), prefix + seg1[::-1] + seg2[::-1] + suffix


def iter_neighbors(solution: list[int], mode: str) -> Iterator[list[int]]:
    for _, neighbor in iter_moves(solution, mode):
        yield neighbor


def random_neighbors(solution: list[int], mode: str, rng: random.Random) -> list[int]:
    generator = rng
    n = len(solution)
    neighbor = solution.copy()

    if mode == "swap":
        i, j = sorted(generator.sample(range(n), 2))
        neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
        return neighbor

    if mode == "insert":
        i, j = generator.sample(range(n), 2)
        item = neighbor.pop(i)
        neighbor.insert(j, item)
        return neighbor

    if mode == "invert2":
        i, j = sorted(generator.sample(range(n), 2))
        neighbor[i : j + 1] = reversed(neighbor[i : j + 1])
        return neighbor

    if mode == "adjacent_swap":
        i = generator.randrange(n - 1)
        neighbor[i], neighbor[i + 1] = neighbor[i + 1], neighbor[i]
        return neighbor

    if mode == "invert3":
        i, j, k = sorted(generator.sample(range(n + 1), 3))
        prefix = neighbor[:i]
        seg1 = neighbor[i:j]
        seg2 = neighbor[j:k]
        suffix = neighbor[k:]

        options = [prefix + seg2 + seg1 + suffix]
        if j - i >= 2:
            options.append(prefix + seg2 + seg1[::-1] + suffix)
        if k - j >= 2:
            options.append(prefix + seg2[::-1] + seg1 + suffix)
        if j - i >= 2 and k - j >= 2:
            options.append(prefix + seg1[::-1] + seg2[::-1] + suffix)

        return generator.choice(options)

    raise ValueError(f"Unknown neighborhood mode: {mode}")
