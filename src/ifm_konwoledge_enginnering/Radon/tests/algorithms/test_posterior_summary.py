from types import SimpleNamespace

import numpy as np

from Radon.algorithms.posterior_summary import (
    data_weight,
    draws_array,
    interval89,
    posterior_array,
    variance_components,
)


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


def test_variance_components_match_hand_calculation():
    icc, n_star = variance_components(np.array([0.3]), np.array([0.8]))
    assert close(icc[0], 0.09 / 0.73) and close(n_star[0], 0.64 / 0.09)


def test_icc_and_n_star_are_linked():
    sa, sy = np.array([0.2, 0.5, 1.0]), np.array([0.8, 0.8, 0.8])
    icc, n_star = variance_components(sa, sy)
    assert np.allclose(icc, 1 / (1 + n_star))  # icc = sa^2/(sa^2+sy^2) = 1/(1+n*)


def test_data_weight_is_one_half_at_n_star_and_shape():
    n_star = np.array([0.64 / 0.09, 4.0])
    w = data_weight(np.array([1, 7, 30]), n_star)
    assert w.shape == (2, 3)
    assert close(data_weight(np.array([4]), np.array([4.0]))[0, 0], 0.5)
    assert abs(w[0, 0] - 0.1233) < 1e-3 and abs(w[0, 2] - 0.8084) < 1e-3  # table from the explanation


def test_shrinkage_formula_equals_precision_weighted_mean():
    sy, sa, mu, ybar, n = 0.8, 0.3, 1.3, 2.0, 1
    precision_form = ((n / sy**2) * ybar + mu / sa**2) / (n / sy**2 + 1 / sa**2)
    w = data_weight(np.array([n]), np.array([sy**2 / sa**2]))[0, 0]
    assert close(w * ybar + (1 - w) * mu, precision_form)
    assert abs(precision_form - 1.386) < 1e-3


def test_draws_array_merges_chains_and_draws():
    values = np.arange(2 * 3 * 4, dtype=float).reshape(2, 3, 4)  # chain, draw, county
    idata = SimpleNamespace(posterior={"a": SimpleNamespace(values=values)},
                            prior={"a": SimpleNamespace(values=values + 100)})
    assert posterior_array(idata, "a").shape == (6, 4)
    assert draws_array(idata, "a", "prior")[0, 0] == 100.0
    assert posterior_array(idata, "a")[3, 0] == values[1, 0, 0]


def test_interval89_quantiles():
    lo, med, hi = interval89(np.linspace(0, 1, 1001))
    assert close(lo, 0.055) and close(med, 0.5) and close(hi, 0.945)
