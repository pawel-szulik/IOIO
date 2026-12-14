import random
from abc import ABC, abstractmethod


class BaseProblem(ABC):
    n: int

    @abstractmethod
    def evaluate(self, permutation: list[int]) -> float:
        raise NotImplementedError

    def random_solution(self, seed: int) -> list[int]:
        rng = random.Random(seed)
        solution = list(range(self.n))
        rng.shuffle(solution)
        return solution
