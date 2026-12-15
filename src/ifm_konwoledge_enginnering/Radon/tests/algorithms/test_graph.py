import numpy as np
from scipy.sparse.csgraph import connected_components as scipy_components

from Radon.algorithms.graph import (
    build_adjacency,
    connected_components,
    degree_distribution,
    degrees,
    is_connected,
    restrict,
)
from Radon.models.county import County
from Radon.models.dataset import Dataset
from Radon.models.description import Description, StateInfo
from Radon.models.house import DataPurpose, HouseData


def toy_dataset(pairs, n=4):
    desc = Description(StateInfo("MN", "Minnesota", "27"), "pCi/L", 0.1, 4.0, ("piwnica", "parter"))
    counties = [County(f"2700{k}", "x", -93.0, 46.0, 10.0, 1.0) for k in range(n)]
    empty = HouseData(DataPurpose.Train, [])
    return Dataset(desc, counties, empty, HouseData(DataPurpose.Test, []),
                   [(f"2700{a}", f"2700{b}") for a, b in pairs], {})


def test_adjacency_is_symmetric_zero_one_with_zero_diagonal():
    W = build_adjacency(toy_dataset([(0, 1), (1, 2), (2, 3)]))
    assert (W == W.T).all() and set(np.unique(W)) == {0.0, 1.0} and (np.diag(W) == 0).all()
    assert W.sum() == 6  # each pair counted twice, as in the assignment (S0 = 6 for a path of 4)
    assert list(degrees(W)) == [1, 2, 2, 1]


def test_connected_graph_and_components():
    W = build_adjacency(toy_dataset([(0, 1), (1, 2), (2, 3)]))
    assert is_connected(W) and connected_components(W) == [[0, 1, 2, 3]]


def test_disconnected_graph_matches_scipy():
    W = build_adjacency(toy_dataset([(0, 1), (2, 3)], n=5))  # county 4 isolated
    ours = connected_components(W)
    n_scipy, labels = scipy_components(W)
    assert len(ours) == n_scipy == 3 and not is_connected(W)
    assert sorted(len(c) for c in ours) == sorted(np.bincount(labels))


def test_degree_distribution_and_restriction():
    W = build_adjacency(toy_dataset([(0, 1), (1, 2), (2, 3)]))
    dd = degree_distribution(W)
    assert (dd["min"], dd["max"], dd["mean"]) == (1, 2, 1.5) and dd["counts"] == {1: 2, 2: 2}
    sub = restrict(W, np.array([True, False, True, True]))  # drops county 1: county 0 loses its neighbour
    assert sub.shape == (3, 3) and list(degrees(sub)) == [0, 1, 1]
