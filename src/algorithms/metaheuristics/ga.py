import random

from src.operators.crossovers import (
    cycle_crossover,
    order_crossover,
    partially_mapped_crossover,
)
from src.operators.selections import (
    rank_selection,
    roulette_selection,
    tournament_selection,
)


def initialize_population(
    n: int,
    population_size: int,
    rng: random.Random,
) -> list[list[int]]:
    if n < 2:
        raise ValueError("n must be at least 2")
    if population_size < 2:
        raise ValueError("population_size must be at least 2")

    population = []
    for _ in range(population_size):
        solution = list(range(n))
        rng.shuffle(solution)
        population.append(solution)

    return population


def select_parent(
    costs: list[float],
    selection: str,
    tournament_size: int,
    rng: random.Random,
) -> int:
    if selection == "tournament":
        return tournament_selection(costs, tournament_size, rng)
    if selection == "rank":
        return rank_selection(costs, rng)
    if selection == "roulette":
        return roulette_selection(costs, rng)

    raise ValueError(f"Unknown selection method: {selection}")



def select_parent(
    costs: list[float],
    selection: str,
    tournament_size: int,
    rng: random.Random,
) -> int:
    if selection == "tournament":
        return tournament_selection(costs, tournament_size, rng)
    if selection == "rank":
        return rank_selection(costs, rng)
    if selection == "roulette":
        return roulette_selection(costs, rng)

    raise ValueError(f"Unknown selection method: {selection}")


def cross_parents(
    parent1: list[int],
    parent2: list[int],
    crossover: str,
    rng: random.Random,
) -> list[int]:
    if crossover == "ox":
        return order_crossover(parent1, parent2, rng)
    if crossover == "pmx":
        return partially_mapped_crossover(parent1, parent2, rng)
    if crossover == "cx":
        return cycle_crossover(parent1, parent2, rng)

    raise ValueError(f"Unknown crossover method: {crossover}")