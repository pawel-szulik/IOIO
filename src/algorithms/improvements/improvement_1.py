import math

import numpy as np

from src.algorithms.constructive.nn import nearest_neighbor
from src.operators.neighborhoods import apply_move


def project_cities(d: np.ndarray) -> np.ndarray:
    # Classical multidimensional scaling, with city 1 at the origin.
    squared = np.square(d, dtype=float)
    means = squared.mean(axis=0)
    gram = -0.5 * (squared - means - means[:, None] + squared.mean())
    values, vectors = np.linalg.eigh(gram)
    if len(values) < 3 or values[-2] <= 1e-12 * values[-1]:
        raise ValueError("A two-dimensional map requires non-collinear cities")

    points = vectors[:, -2:] * np.sqrt(values[-2:])
    return points - points[0]


def orientation(a: list[float], b: list[float], c: list[float]) -> int:
    area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if abs(area) <= 1e-12:
        return 0
    return 1 if area > 0 else -1


def intersects(
    a: list[float],
    b: list[float],
    c: list[float],
    d: list[float],
) -> bool:
    for axis in (0, 1):
        if max(a[axis], b[axis]) < min(c[axis], d[axis]) - 1e-12:
            return False
        if max(c[axis], d[axis]) < min(a[axis], b[axis]) - 1e-12:
            return False

    return (
        orientation(a, b, c) * orientation(a, b, d) <= 0
        and orientation(c, d, a) * orientation(c, d, b) <= 0
    )


def remove_crossings(tour: list[int], points: np.ndarray) -> list[int]:
    n = len(tour)
    if sorted(tour) != list(range(len(points))):
        raise ValueError("Expected a permutation of all cities")

    scale = float(np.max(np.abs(points)))
    if scale == 0:
        raise ValueError("Coincident cities on the map")
    coords = (points / scale).tolist()
    if len({tuple(point) for point in coords}) != n:
        raise ValueError("Coincident cities on the map")

    current = tour.copy()
    while True:
        crossing = False
        move = None
        for i in range(n - 2):
            a, b = coords[current[i]], coords[current[i + 1]]
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue

                c, d = coords[current[j]], coords[current[(j + 1) % n]]
                if not intersects(a, b, c, d):
                    continue

                crossing = True
                # A strict decrease avoids cycles for overlapping collinear edges.
                if math.dist(a, c) + math.dist(b, d) < math.dist(a, b) + math.dist(
                    c, d
                ):
                    move = (i + 1, j)
                    break
            if move is not None:
                break

        if not crossing:
            return current
        if move is None:
            raise ValueError("Overlapping edges cannot be resolved on this map")

        current = apply_move(current, "invert2", move)


def geometric_nn(d: np.ndarray, start: int = 0) -> list[int]:
    points = project_cities(d)
    tour = nearest_neighbor(d, start)
    return remove_crossings(tour, points)
