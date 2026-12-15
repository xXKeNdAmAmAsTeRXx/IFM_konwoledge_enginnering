import math

import numpy as np
import pytest

from Radon.models.house import DataPurpose
from Radon.models.model_data import ModelData
from Radon.network.other_models import NaivePredictor
from scipy.stats import norm


def make(county_idx, floor, y, purpose=DataPurpose.Train):
    y = np.array(y, dtype=float)
    return ModelData(purpose, ["A", "B", "C"], np.array(county_idx), np.array(floor),
                     np.exp(y), y, np.zeros(3))


def toy_train():
    # A: basement 1, 3 and ground 0; B: basement 2 only; C: no data
    return make([0, 0, 0, 1], [0, 0, 1, 0], [1, 3, 0, 2])


def test_predictions_use_cell_mean_then_state_floor_mean():
    p = NaivePredictor(toy_train())
    got = p.predict(np.array([0, 0, 1, 1, 2, 2]), np.array([0, 1, 0, 1, 0, 1]))
    # A/basement 2, A/ground 0, B/basement 2, B/ground -> state ground mean 0,
    # C/basement -> state basement mean (1+3+2)/3 = 2, C/ground -> 0
    assert np.allclose(got, [2, 0, 2, 0, 2, 0])


def test_sigma_is_training_sd_of_y():
    p = NaivePredictor(toy_train())
    assert abs(p.sigma - np.std([1, 3, 0, 2], ddof=1)) < 1e-12


def test_score_separates_known_and_new_counties():
    p = NaivePredictor(toy_train())
    test = make([0, 2], [0, 0], [4.0, 0.0], DataPurpose.Test)  # A known (pred 2), C new (pred 2)
    s = p.score(test)
    assert s.n_known == 1 and s.n_new == 1
    assert abs(s.rmse_known - 2.0) < 1e-12 and abs(s.rmse_new - 2.0) < 1e-12
    assert abs(s.lpd_known - norm.logpdf(4.0, 2.0, p.sigma)) < 1e-12


def test_naive_predictor_refuses_test_data():
    with pytest.raises(ValueError, match="Test"):
        NaivePredictor(make([0], [0], [1.0], DataPurpose.Test))
