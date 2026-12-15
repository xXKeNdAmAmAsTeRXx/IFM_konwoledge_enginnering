import math

import numpy as np
from scipy.stats import norm

from Radon.algorithms.evaluation import known_county_mask, score_predictions
from Radon.algorithms.posterior_summary import explained_variance_share
from Radon.models.house import DataPurpose
from Radon.models.model_data import ModelData


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


def test_single_draw_lpd_is_normal_log_density():
    s = score_predictions(np.array([[0.0, 1.0]]), np.array([2.0]), np.array([1.0, 1.0]),
                          np.array([True, False]))
    assert close(s.lpd_known, norm.logpdf(1.0, 0.0, 2.0))
    assert close(s.lpd_new, norm.logpdf(1.0, 1.0, 2.0))
    assert s.n_known == 1 and s.n_new == 1


def test_lpd_averages_density_before_logging():
    # y = 0; draws predict N(0, 1) and N(2, 1): log of the MEAN density, not the mean of logs
    mu = np.array([[0.0], [2.0]])
    s = score_predictions(mu, np.ones(2), np.array([0.0]), np.array([True]))
    expected = math.log(0.5 * norm.pdf(0.0) + 0.5 * norm.pdf(-2.0))
    assert close(s.lpd_known, expected)
    mean_of_logs = 0.5 * (norm.logpdf(0.0) + norm.logpdf(-2.0))
    assert expected > mean_of_logs  # Jensen: the two differ


def test_rmse_uses_predictive_mean_and_groups():
    mu = np.array([[1.0, 5.0], [3.0, 5.0]])  # predictive means 2 and 5
    s = score_predictions(mu, np.ones(2), np.array([0.0, 8.0]), np.array([True, False]))
    assert close(s.rmse_known, 2.0) and close(s.rmse_new, 3.0)


def test_empty_group_gives_nan():
    s = score_predictions(np.array([[0.0]]), np.ones(1), np.array([0.0]), np.array([True]))
    assert math.isnan(s.lpd_new) and math.isnan(s.rmse_new) and s.n_new == 0


def make_data(county_idx, floor, y, purpose=DataPurpose.Train):
    return ModelData(purpose, ["A", "B", "C"], np.array(county_idx), np.array(floor),
                     np.exp(np.array(y, dtype=float)), np.array(y, dtype=float), np.zeros(3))


def test_known_county_mask():
    train = make_data([0, 0, 1], [0, 1, 0], [1, 2, 3])
    test = make_data([0, 2, 1], [0, 0, 1], [1, 1, 1], DataPurpose.Test)
    assert list(known_county_mask(train, test)) == [True, False, True]


def test_explained_variance_share():
    share = explained_variance_share(np.array([0.30, 0.30]), np.array([0.15, 0.30]))
    assert close(share[0], 0.75) and close(share[1], 0.0)
    assert len(explained_variance_share(np.ones(5), np.ones(3))) == 3
