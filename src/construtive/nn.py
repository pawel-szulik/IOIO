import numpy as np


def nearest_neighbor(d: np.ndarray, start: int = 1) -> list[int]:
    n = d.shape[0]
    if n == 0:
        return []
    if not (1 <= start <= n):
        raise ValueError(f"Start city must be in range [0, {n - 1}], got {start}")

    visited = [False] * n
    current = start
    visited[current] = True
    tour = [current]

    for _ in range(n - 1):
        nearest_city = -1
        min_dist = float("inf")
        for candidate in range(n):
            if not visited[candidate] and d[current, candidate] < min_dist:
                min_dist = float(d[current, candidate])
                nearest_city = candidate
        if nearest_city == -1:
            break
        visited[nearest_city] = True
        tour.append(nearest_city + 1)
        current = nearest_city

    return tour
