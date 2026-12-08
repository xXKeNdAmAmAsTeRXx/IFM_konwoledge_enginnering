from types import SimpleNamespace

import numpy as np
from scipy.stats import norm

from Radon.algorithms.predictions import (
    county_risk_table,
    linear_predictor,
    posterior_predictive_y,
    predictive_p_value,
    share_above,
)
from Radon.models.fit_result import FitResult


def fake_fit(varying_slopes=False, **posterior):
    """FitResult-like object; each posterior array has shape (chain=1, draw, ...)."""
    data = {k: SimpleNamespace(values=np.asarray(v, dtype=float)[None]) for k, v in posterior.items()}
    return FitResult("fake", SimpleNamespace(posterior=data), 0.0, 0, 1, 0.9, 0, varying_slopes)


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


def test_linear_predictor_county_intercepts_and_common_slope():
    fit = fake_fit(a=[[1.0, 2.0, 3.0], [10.0, 20.0, 30.0]], beta=[-0.5, -1.0])
    mu = linear_predictor(fit, np.array([2, 0, 1]), np.array([0, 1, 1]))
    assert mu.shape == (2, 3)
    assert np.allclose(mu[0], [3.0, 1.0 - 0.5, 2.0 - 0.5])
    assert np.allclose(mu[1], [30.0, 10.0 - 1.0, 20.0 - 1.0])


def test_linear_predictor_pooled_model_has_scalar_intercept():
    fit = fake_fit(a=[1.0, 2.0], beta=[-0.5, -0.5])
    mu = linear_predictor(fit, np.array([5, 7, 3]), np.array([0, 1, 0]))
    assert np.allclose(mu, [[1.0, 0.5, 1.0], [2.0, 1.5, 2.0]])


def test_linear_predictor_varying_slopes_uses_county_slope():
    fit = fake_fit(varying_slopes=True, a=[[1.0, 2.0]], b=[[-1.0, -2.0]], beta=[[9.0]])
    mu = linear_predictor(fit, np.array([0, 1, 1]), np.array([1, 1, 0]))
    assert np.allclose(mu, [[0.0, 0.0, 2.0]])


def test_county_risk_hand_computed():
    S, J = 50, 2
    a = np.tile([np.log(4.0), 0.0], (S, 1))  # geometric means 4 and 1
    rows = county_risk_table(a, np.full(S, np.log(0.5)), np.ones(S), ["A", "B"],
                             {"A": "Alfa", "B": "Beta"}, np.array([3, 0]), 4.0)
    first, second = rows
    assert first.name == "Alfa" and first.n_train == 3 and second.n_train == 0
    assert close(first.geo_mean, 4.0) and close(second.geo_mean, 1.0)
    assert close(first.p_basement, 0.5)  # median exactly at the threshold
    assert close(first.p_ground, norm.sf(np.log(4.0) - np.log(4.0) - np.log(0.5)))
    assert close(second.p_basement, norm.sf(np.log(4.0)))
    assert close(first.geo_mean_lo, first.geo_mean_hi)  # no spread: identical draws


def test_county_risk_accepts_county_specific_slopes():
    a = np.zeros((10, 2))
    slope = np.tile([0.0, np.log(4.0)], (10, 1))
    rows = county_risk_table(a, slope, np.ones(10), ["A", "B"], {"A": "a", "B": "b"},
                             np.array([1, 1]), 4.0)
    assert close(rows[0].p_ground, norm.sf(np.log(4.0)))
    assert close(rows[1].p_ground, 0.5)


def test_share_above_by_floor_and_p_value():
    y_rep = np.log(np.array([[1.0, 5.0, 4.0, 2.0], [5.0, 5.0, 5.0, 5.0]]))
    floor = np.array([0, 0, 1, 1])
    basement, ground = share_above(y_rep, floor, 4.0)
    assert np.allclose(basement, [0.5, 1.0]) and np.allclose(ground, [0.5, 1.0])  # R >= 4 counts
    assert predictive_p_value(np.array([0.1, 0.5, 0.9, 0.9]), 0.5) == 0.75


def test_posterior_predictive_draws_have_requested_mean_and_spread():
    rng = np.random.default_rng(0)
    mu = np.zeros((20000, 1)) + 1.0
    y = posterior_predictive_y(mu, np.full(20000, 0.5), rng)
    assert abs(y.mean() - 1.0) < 0.02 and abs(y.std() - 0.5) < 0.02
