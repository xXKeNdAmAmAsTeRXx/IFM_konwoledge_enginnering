from collections import deque

import numpy as np

from Radon.models.dataset import Dataset


def build_adjacency(dataset: Dataset) -> np.ndarray:
    """Symmetric 0/1 adjacency matrix W, rows and columns in the order of dataset.counties."""
    index = {c.code: i for i, c in enumerate(dataset.counties)}
    W = np.zeros((len(index), len(index)))
    for a, b in dataset.neighbor_pairs:
        W[index[a], index[b]] = W[index[b], index[a]] = 1.0
    return W


def degrees(W: np.ndarray) -> np.ndarray:
    """Number of neighbours d_i of every county."""
    return W.sum(axis=1).astype(int)


def restrict(W: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Adjacency of the subgraph on the counties in `mask` (some may lose all neighbours)."""
    return W[np.ix_(mask, mask)]


def connected_components(W: np.ndarray) -> list[list[int]]:
    """Connected components found by our own breadth-first search."""
    n = len(W)
    seen = np.zeros(n, dtype=bool)
    components = []
    for start in range(n):
        if seen[start]:
            continue
        seen[start] = True
        queue, component = deque([start]), []
        while queue:
            node = queue.popleft()
            component.append(node)
            for nxt in np.flatnonzero(W[node]):
                if not seen[nxt]:
                    seen[nxt] = True
                    queue.append(nxt)
        components.append(sorted(component))
    return components


def is_connected(W: np.ndarray) -> bool:
    return len(connected_components(W)) == 1


def degree_distribution(W: np.ndarray) -> dict:
    """Minimum, mean, maximum number of neighbours and a {degree: number of counties} table."""
    d = degrees(W)
    values, counts = np.unique(d, return_counts=True)
    return {"min": int(d.min()), "mean": float(d.mean()), "max": int(d.max()),
            "counts": {int(v): int(c) for v, c in zip(values, counts)}}
