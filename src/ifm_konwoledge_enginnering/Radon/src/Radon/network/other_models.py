import numpy as np

from Radon.algorithms.evaluation import known_county_mask, score_predictions
from Radon.algorithms.guards import require_train_data
from Radon.models.model_data import ModelData
from Radon.models.test_scores import TestScores


class NaivePredictor:
    """Baseline: mean y of the training houses in the same county and on the same floor.

    If the county has no training house on that floor, the state mean of y on that floor
    is used. For a density it needs a spread: sigma is the sd of y over all training houses
    (an assumption of this baseline, there is no model that provides one).
    Same `score` interface as for fitted models, so they can be swapped in a notebook.
    """

    name = "predykcja naiwna"

    def __init__(self, train: ModelData):
        require_train_data(train)
        n_counties = len(train.county_codes)
        self._train = train
        self._sum = np.zeros((n_counties, 2))
        self._n = np.zeros((n_counties, 2), dtype=int)
        np.add.at(self._sum, (train.county_idx, train.floor), train.y)
        np.add.at(self._n, (train.county_idx, train.floor), 1)
        overall = float(train.y.mean())
        self._state_mean = [
            float(train.y[train.floor == f].mean()) if (train.floor == f).any() else overall
            for f in (0, 1)
        ]
        self.sigma = float(train.y.std(ddof=1))

    def predict(self, county_idx: np.ndarray, floor: np.ndarray) -> np.ndarray:
        n = self._n[county_idx, floor]
        cell_mean = self._sum[county_idx, floor] / np.maximum(n, 1)
        fallback = np.array(self._state_mean)[floor]
        return np.where(n > 0, cell_mean, fallback)

    def score(self, test: ModelData) -> TestScores:
        mu = self.predict(test.county_idx, test.floor)[None, :]
        known = known_county_mask(self._train, test)
        return score_predictions(mu, np.array([self.sigma]), test.y, known)
