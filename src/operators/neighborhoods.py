from collections.abc import Iterator


def iter_neighbors(solution: list[int], mode: str) -> Iterator[list[int]]:
    n = len(solution)

    if mode == "swap":
        for i in range(n - 1):
            for j in range(i + 1, n):
                neighbor = solution.copy()
                neighbor[i], neighbor[j] = neighbor[j], neighbor[i]
                yield neighbor
    elif mode == "insert":
        for i in range(n):
            for j in range(n):
                if i == j or j == i - 1:
                    continue
                neighbor = solution.copy()
                item = neighbor.pop(i)
                neighbor.insert(j, item)
                yield neighbor
    elif mode == "invert2":
        for i in range(n - 1):
            for j in range(i + 1, n):
                neighbor = solution.copy()
                neighbor[i : j + 1] = reversed(neighbor[i : j + 1])
                yield neighbor
    elif mode == "adjacent_swap":
        for i in range(n - 1):
            neighbor = solution.copy()
            neighbor[i], neighbor[i + 1] = neighbor[i + 1], neighbor[i]
            yield neighbor
    elif mode == "invert3":
        for i in range(n - 2):
            for j in range(i + 1, n):
                for k in range(j + 1, n + 1):
                    prefix = solution[:i]
                    seg1 = solution[i:j]
                    seg2 = solution[j:k]
                    suffix = solution[k:]

                    yield prefix + seg2 + seg1 + suffix
                    if j - i >= 2:
                        yield prefix + seg2 + seg1[::-1] + suffix
                    if k - j >= 2:
                        yield prefix + seg2[::-1] + seg1 + suffix
                    if j - i >= 2 and k - j >= 2:
                        yield prefix + seg1[::-1] + seg2[::-1] + suffix
    else:
        raise ValueError(f"Unknown neighborhood mode: {mode}")
