import random
from collections.abc import Iterator


def apply_move(solution: list[int], mode: str, move: tuple[int, ...]) -> list[int]:
    neighbor = solution.copy()

    if mode == "swap":
        i, j = move
        neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
        return neighbor

    if mode == "insert":
        i, j = move
        item = neighbor.pop(i)
        neighbor.insert(j, item)
        return neighbor

    if mode == "invert2":
        i, j = move
        neighbor[i : j + 1] = reversed(neighbor[i : j + 1])
        return neighbor

    if mode == "adjacent_swap":
        i, _ = move
        neighbor[i], neighbor[i + 1] = neighbor[i + 1], neighbor[i]
        return neighbor

    raise ValueError(f"Unknown neighborhood mode: {mode}")


def move_to_tabu_attr(
    solution: list[int], mode: str, move: tuple[int, ...]
) -> tuple[int, ...]:
    if mode in ("swap", "adjacent_swap", "invert2"):
        i, j = move
        a, b = solution[i], solution[j]
        return min(a, b), max(a, b)

    if mode == "insert":
        i, j = move
        return solution[i], solution[j]

    raise ValueError(f"Unknown neighborhood mode: {mode}")


def count_moves(n: int, mode: str) -> int:
    if mode in ("swap", "invert2"):
        return n * (n - 1) // 2
    if mode == "adjacent_swap":
        return max(0, n - 1)
    if mode == "insert":
        return (n - 1) * (n - 1) if n >= 2 else 0
    raise ValueError(f"Unknown neighborhood mode: {mode}")


def iter_move_descriptors(n: int, mode: str) -> Iterator[tuple[int, ...]]:
    if mode in ("swap", "invert2"):
        for i in range(n - 1):
            for j in range(i + 1, n):
                yield i, j
    elif mode == "adjacent_swap":
        for i in range(n - 1):
            yield i, i + 1
    elif mode == "insert":
        for i in range(n):
            for j in range(n):
                if i != j and j != i - 1:
                    yield i, j
    else:
        raise ValueError(f"Unknown neighborhood mode: {mode}")


def random_move_descriptor(n: int, mode: str, rng: random.Random) -> tuple[int, ...]:
    if n < 2:
        raise ValueError(f"Neighborhood '{mode}' requires at least 2 elements, got {n}")

    if mode in ("swap", "invert2"):
        i, j = sorted(rng.sample(range(n), 2))
        return i, j

    if mode == "adjacent_swap":
        i = rng.randrange(n - 1)
        return i, i + 1

    if mode == "insert":
        while True:
            i, j = rng.sample(range(n), 2)
            if j != i - 1:
                return i, j

    raise ValueError(f"Unknown neighborhood mode: {mode}")


def sample_move_descriptors(
    n: int,
    mode: str,
    sample_size: int | None,
    rng: random.Random,
) -> Iterator[tuple[int, ...]]:
    if sample_size is None:
        yield from iter_move_descriptors(n, mode)
        return

    if sample_size <= 0:
        raise ValueError("sample_size must be positive")

    total = count_moves(n, mode)
    if sample_size >= total:
        yield from iter_move_descriptors(n, mode)
        return

    seen: set[tuple[int, ...]] = set()
    while len(seen) < sample_size:
        seen.add(random_move_descriptor(n, mode, rng))
    yield from seen


def iter_moves(
    solution: list[int], mode: str
) -> Iterator[tuple[tuple[int, ...], list[int]]]:
    for move in iter_move_descriptors(len(solution), mode):
        yield move_to_tabu_attr(solution, mode, move), apply_move(solution, mode, move)


def sample_moves(
    solution: list[int],
    mode: str,
    sample_size: int | None,
    rng: random.Random,
) -> Iterator[tuple[tuple[int, ...], list[int]]]:
    for move in sample_move_descriptors(len(solution), mode, sample_size, rng):
        yield move_to_tabu_attr(solution, mode, move), apply_move(solution, mode, move)


def iter_neighbors(solution: list[int], mode: str) -> Iterator[list[int]]:
    for move in iter_move_descriptors(len(solution), mode):
        yield apply_move(solution, mode, move)


def random_neighbors(solution: list[int], mode: str, rng: random.Random) -> list[int]:
    move = random_move_descriptor(len(solution), mode, rng)
    return apply_move(solution, mode, move)
