import random
from collections import Counter


def tournament_selection(
    costs: list[float],
    tournament_size: int,
    rng: random.Random,
    excluded: int | None = None,
) -> int:
    if not 1 <= tournament_size <= len(costs):
        raise ValueError("tournament_size must be between 1 and population size")

    size = len(costs) - int(excluded is not None)
    if size == 0:
        raise ValueError("No candidates left")

    candidates = rng.sample(range(size), min(tournament_size, size))
    if excluded is not None:
        candidates = [i if i < excluded else i + 1 for i in candidates]
    return min(candidates, key=lambda i: costs[i])


def rank_weights(costs: list[float], s: float) -> list[float]:
    if not costs:
        raise ValueError("costs must not be empty")
    if not 1.0 <= s <= 2.0:
        raise ValueError("s must be between 1 and 2")

    n = len(costs)
    if n == 1:
        return [1.0]

    counts = Counter(costs)
    weights = {}
    rank = 1
    for cost in sorted(counts):
        mean_rank = rank + (counts[cost] - 1) / 2
        weights[cost] = (s - (2 * s - 2) * (mean_rank - 1) / (n - 1)) / n
        rank += counts[cost]

    return [weights[cost] for cost in costs]


def roulette_weights(costs: list[float], method: str) -> list[float]:
    if not costs:
        raise ValueError("costs must not be empty")

    low, high = min(costs), max(costs)
    if low < 0:
        raise ValueError("costs must be non-negative")

    if method == "inverse":
        if low == 0:
            return [float(cost == 0) for cost in costs]
        return [1.0 / cost for cost in costs]
    if method == "difference":
        epsilon = 0.05 * (high - low) if high > low else 1.0
        return [high - cost + epsilon for cost in costs]

    raise ValueError(f"Unknown roulette method: {method}")


def weighted_selection(
    weights: list[float],
    rng: random.Random,
    excluded: int | None = None,
) -> int:
    if excluded is not None:
        weights = weights.copy()
        weights[excluded] = 0.0
        if not any(weights):
            weights = [float(i != excluded) for i in range(len(weights))]

    return rng.choices(range(len(weights)), weights=weights, k=1)[0]


def rank_selection(
    costs: list[float],
    rng: random.Random,
    s: float = 1.7,
    excluded: int | None = None,
) -> int:
    return weighted_selection(rank_weights(costs, s), rng, excluded)


def roulette_selection(
    costs: list[float],
    rng: random.Random,
    method: str = "inverse",
    excluded: int | None = None,
) -> int:
    return weighted_selection(roulette_weights(costs, method), rng, excluded)
