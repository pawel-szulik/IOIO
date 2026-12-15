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