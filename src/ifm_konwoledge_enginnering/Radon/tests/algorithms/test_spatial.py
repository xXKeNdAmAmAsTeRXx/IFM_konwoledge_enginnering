import numpy as np
import pytest

from Radon.algorithms.spatial import (
    icar_covariance,
    icar_precision,
    icar_scaling_factor,
    moran_exact_p_value,
    moran_permutation_test,
    moran_posterior,
    morans_i,
    neighbor_mean,
    posterior_correlation,
)

PATH4 = np.array([[0, 1, 0, 0], [1, 0, 1, 0], [0, 1, 0, 1], [0, 0, 1, 0]], dtype=float)
PATH3 = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=float)


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


def test_morans_i_example_from_the_assignment():
    assert close(morans_i([1, 2, 3, 4], PATH4), 1 / 3)  # n/S0 = 4/6, sum w z z = 2.5, sum z^2 = 5


def test_alternating_values_give_negative_i():
    assert morans_i([1, 3, 1, 3], PATH4) < 0


def test_exact_p_value_is_two_of_24():
    assert close(moran_exact_p_value([1, 2, 3, 4], PATH4), 2 / 24)  # only 1,2,3,4 and 4,3,2,1


def test_permutation_test_approximates_the_exact_p_value():
    r = moran_permutation_test([1, 2, 3, 4], PATH4, n_perm=20000, rng=np.random.default_rng(0))
    assert abs(r.p_value - 2 / 24) < 0.01
    assert close(r.i_obs, 1 / 3) and close(r.expected, -1 / 3) and r.n == 4 and r.n_perm == 20000


def test_p_value_is_never_zero_and_smallest_is_one_over_b_plus_one():
    x = np.arange(30.0)
    path = np.zeros((30, 30))
    for i in range(29):
        path[i, i + 1] = path[i + 1, i] = 1.0
    r = moran_permutation_test(x, path, n_perm=999, rng=np.random.default_rng(1))
    assert r.p_value == 0.001  # perfectly ordered values: no permutation reaches I_obs


def test_mean_of_permutation_distribution_is_minus_one_over_n_minus_one():
    rng = np.random.default_rng(2)
    z = np.array([1.0, 2.0, 4.0, 7.0, 11.0])
    W = np.ones((5, 5)) - np.eye(5) * 1.0
    W[0, 4] = W[4, 0] = 0
    values = [morans_i(rng.permutation(z), W) for _ in range(20000)]
    assert abs(np.mean(values) - (-1 / 4)) < 0.01


def test_isolated_counties_are_allowed_but_empty_graph_is_not():
    W = np.zeros((4, 4)); W[0, 1] = W[1, 0] = 1  # counties 2, 3 lost all neighbours
    assert np.isfinite(morans_i([1, 2, 5, 9], W))
    with pytest.raises(ValueError, match="bez żadnej pary"):
        morans_i([1, 2, 3], np.zeros((3, 3)))


def test_constant_values_are_rejected():
    with pytest.raises(ValueError, match="równe"):
        morans_i([2, 2, 2, 2], PATH4)


def test_posterior_i_equals_draw_by_draw_loop():
    rng = np.random.default_rng(3)
    draws = rng.normal(size=(50, 4))
    loop = np.array([morans_i(d, PATH4) for d in draws])
    assert np.allclose(moran_posterior(draws, PATH4), loop)


def test_icar_precision_and_pseudoinverse_from_the_assignment():
    assert np.allclose(icar_precision(PATH3), [[1, -1, 0], [-1, 2, -1], [0, -1, 1]])
    expected = np.array([[5, -1, -4], [-1, 2, -1], [-4, -1, 5]]) / 9
    cov = icar_covariance(PATH3)
    assert np.allclose(cov, expected)
    assert np.allclose(cov, np.linalg.pinv(icar_precision(PATH3), hermitian=True))
    assert np.allclose(cov.sum(axis=1), 0)  # sum-to-zero constraint


def test_scaling_factor_of_the_three_county_path():
    assert close(icar_scaling_factor(PATH3), (5 / 9 * 2 / 9 * 5 / 9) ** (1 / 3))
    assert abs(icar_scaling_factor(PATH3) - 0.4094) < 1e-4


def test_scaling_factor_rejects_disconnected_graph():
    W = np.zeros((4, 4)); W[0, 1] = W[1, 0] = W[2, 3] = W[3, 2] = 1
    with pytest.raises(ValueError, match="spójny"):
        icar_scaling_factor(W)


def test_neighbor_mean_and_isolated_county():
    W = np.zeros((4, 4)); W[0, 1] = W[1, 0] = W[1, 2] = W[2, 1] = 1  # county 3 isolated
    got = neighbor_mean(W, np.array([10.0, 20.0, 40.0, 5.0]))
    assert np.allclose(got[:3], [20.0, 25.0, 20.0]) and np.isnan(got[3])


def test_posterior_correlation_matches_numpy():
    rng = np.random.default_rng(4)
    draws, u = rng.normal(size=(30, 12)), rng.normal(size=12)
    expected = np.array([np.corrcoef(d, u)[0, 1] for d in draws])
    assert np.allclose(posterior_correlation(draws, u), expected)
    mask = np.arange(12) < 8
    assert np.allclose(posterior_correlation(draws, u, mask),
                       [np.corrcoef(d[:8], u[:8])[0, 1] for d in draws])
