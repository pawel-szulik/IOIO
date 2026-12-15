import random
from collections.abc import Callable

from src.operators.crossovers import (
    cycle_crossover,
    order_crossover,
    partially_mapped_crossover,
)
from src.operators.neighborhoods import random_neighbors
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


def genetic_algorithm(
    n: int,
    evaluate_fn: Callable[[list[int]], float],
    population_size: int,
    generations: int,
    selection: str,
    tournament_size: int,
    crossover: str,
    pc: float,
    pm: float,
    mode: str,
    elite_size: int,
    seed: int,
) -> tuple[list[int], float]:
    if generations < 1:
        raise ValueError("generations must be positive")
    if not 0 <= elite_size < population_size:
        raise ValueError("elite_size must be between 0 and population_size - 1")
    if not 0.0 <= pc <= 1.0 or not 0.0 <= pm <= 1.0:
        raise ValueError("pc and pm must be between 0 and 1")
    if crossover not in ("ox", "pmx", "cx"):
        raise ValueError(f"Unknown crossover method: {crossover}")
    if mode not in ("swap", "insert", "invert2"):
        raise ValueError(f"Unknown mutation mode: {mode}")

    rng = random.Random(seed)
    population = initialize_population(n, population_size, rng)
    costs = [evaluate_fn(solution) for solution in population]

    best_idx = costs.index(min(costs))
    best = population[best_idx].copy()
    best_cost = costs[best_idx]

    for _ in range(generations):
        elite = sorted(range(population_size), key=lambda i: costs[i])[:elite_size]
        next_population = [population[i].copy() for i in elite]
        next_costs = [costs[i] for i in elite]

        while len(next_population) < population_size:
            i = select_parent(costs, selection, tournament_size, rng)

            if rng.random() < pc:
                j = select_parent(costs, selection, tournament_size, rng)
                child = cross_parents(population[i], population[j], crossover, rng)
            else:
                child = population[i].copy()

            if rng.random() < pm:
                child = random_neighbors(child, mode, rng)

            cost = evaluate_fn(child)
            next_population.append(child)
            next_costs.append(cost)

            if cost < best_cost:
                best = child.copy()
                best_cost = cost

        population = next_population
        costs = next_costs

    return best, best_cost


