import numpy as np
import pytest

from Radon.algorithms.prior_predictive import (
    prior_predictive_stats,
    simulate_prior_draws,
    summarize_prior_stats,
)
from Radon.models.priors import VAGUE_PRIORS, WEAK_PRIORS


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


def test_stats_on_hand_computed_case():
    # county 0: geometric mean 4, county 1: geometric mean 1; ground-floor factor 0.5
    a = np.array([[np.log(4.0), 0.0]])
    beta = np.array([np.log(0.5)])
    sigma_y = np.array([1e-6])  # almost deterministic houses
    county_idx = np.array([0, 1, 0])
    floor = np.array([0, 0, 1])
    s = prior_predictive_stats(a, beta, sigma_y, county_idx, floor, action_level=4.0)
    assert close(s.ratio_max_min[0], 4.0) and close(s.floor_ratio[0], 0.5)
    # basement: house in county 0 sits exactly at the threshold (P = 0.5), county 1 far below
    assert close(s.share_above_basement[0], 0.25, 1e-6)
    assert close(s.share_above_ground[0], 0.0, 1e-6)  # exp(mu) = 2 < 4


def test_pooled_model_has_ratio_one_and_one_intercept():
    s = prior_predictive_stats(np.array([0.0, 1.0]), np.zeros(2), np.ones(2),
                               np.array([3, 5, 2]), np.array([0, 1, 0]), 4.0)
    assert s.geo_mean.shape == (2, 1) and list(s.ratio_max_min) == [1.0, 1.0]


def test_probability_of_exceeding_is_mean_of_normal_tail():
    # one house, mu = 0, sigma = 1, threshold log(4): P(y > 1.386) = 0.08283
    s = prior_predictive_stats(np.array([0.0]), np.array([0.0]), np.array([1.0]),
                               np.array([0]), np.array([0]), 4.0)
    assert close(s.share_above_basement[0], 0.08283, 1e-5)


def test_simulated_draws_shapes_and_kinds():
    rng = np.random.default_rng(0)
    d0 = simulate_prior_draws("M0", WEAK_PRIORS, 7, 100, rng)
    d1 = simulate_prior_draws("M1", WEAK_PRIORS, 7, 100, rng)
    d2 = simulate_prior_draws("M2", WEAK_PRIORS, 7, 100, rng)
    assert d0["a"].shape == (100,) and d1["a"].shape == d2["a"].shape == (100, 7)
    assert (d2["sigma_y"] >= 0).all()
    with pytest.raises(ValueError, match="nieznany model"):
        simulate_prior_draws("M9", WEAK_PRIORS, 7, 10, rng)


def test_partial_pooling_prior_spreads_counties_less_than_no_pooling():
    rng = np.random.default_rng(1)
    idx, fl = np.arange(30), np.zeros(30, dtype=int)
    ratios = {}
    for kind in ("M1", "M2"):
        d = simulate_prior_draws(kind, WEAK_PRIORS, 30, 2000, rng)
        ratios[kind] = np.median(prior_predictive_stats(d["a"], d["beta"], d["sigma_y"], idx, fl, 4.0).ratio_max_min)
    assert ratios["M2"] < ratios["M1"] / 5


def test_vague_priors_imply_absurd_concentrations():
    rng = np.random.default_rng(2)
    idx, fl = np.arange(20), np.zeros(20, dtype=int)
    d = simulate_prior_draws("M2", VAGUE_PRIORS, 20, 2000, rng)
    s = prior_predictive_stats(d["a"], d["beta"], d["sigma_y"], idx, fl, 4.0)
    assert np.mean(s.geo_mean > 100) > 0.2  # a fifth of the counties above 100 pCi/L
    rows = dict(summarize_prior_stats(s))
    assert float(rows["P(średnia geometryczna hrabstwa > 100 pCi/L)"]) > 0.2


def test_group_without_houses_gives_nan_instead_of_warning():
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("error")  # any RuntimeWarning would fail the test
        s = prior_predictive_stats(np.array([0.0, 1.0]), np.zeros(2), np.ones(2),
                                   np.array([0, 0]), np.array([0, 0]), 4.0)
    assert np.isnan(s.share_above_ground).all() and not np.isnan(s.share_above_basement).any()
