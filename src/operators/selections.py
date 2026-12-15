import random


def tournament_selection(
    costs: list[float],
    tournament_size: int,
    rng: random.Random,
) -> int:
    if not 1 <= tournament_size <= len(costs):
        raise ValueError("tournament_size must be between 1 and population size")

    candidates = rng.sample(range(len(costs)), tournament_size)
    return min(candidates, key=lambda i: costs[i])

def rank_selection(costs: list[float], rng: random.Random) -> int:
    if not costs:
        raise ValueError("costs must not be empty")

    unique_costs = sorted(set(costs), reverse=True)
    ranks = {cost: rank for rank, cost in enumerate(unique_costs, start=1)}
    weights = [ranks[cost] for cost in costs]

    return rng.choices(range(len(costs)), weights=weights, k=1)[0]

def roulette_selection(costs: list[float], rng: random.Random) -> int:
    if not costs:
        raise ValueError("costs must not be empty")
    if min(costs) < 0:
        raise ValueError("costs must be non-negative")

    weights = [1.0 / (1.0 + cost) for cost in costs]

    return rng.choices(range(len(costs)), weights=weights, k=1)[0]


