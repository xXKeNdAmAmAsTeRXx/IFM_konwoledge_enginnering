import numpy as np
from scipy.special import logsumexp
from scipy.stats import norm

from Radon.algorithms.posterior_summary import draws_array
from Radon.algorithms.predictions import linear_predictor
from Radon.models.fit_result import FitResult
from Radon.models.model_data import ModelData
from Radon.models.test_scores import TestScores


def known_county_mask(train: ModelData, test: ModelData) -> np.ndarray:
    """True for test houses whose county has at least one training house."""
    n_train = np.bincount(train.county_idx, minlength=len(train.county_codes))
    return n_train[test.county_idx] > 0


def score_predictions(mu: np.ndarray, sigma_y: np.ndarray, y: np.ndarray, known: np.ndarray) -> TestScores:
    """Mean log predictive density and RMSE of the predictive mean, for known / new counties.

    lpd_i = log (1/S) sum_s N(y_i | mu_i^(s), sigma_y^(s)): the density is averaged over draws
    first and only then logged. mu: (S, n_houses); sigma_y: (S,).
    """
    log_density = norm.logpdf(y[None, :], loc=mu, scale=np.asarray(sigma_y)[:, None])
    lpd = logsumexp(log_density, axis=0) - np.log(mu.shape[0])
    squared_error = (y - mu.mean(axis=0)) ** 2

    def mean_of(values, mask):
        return float(values[mask].mean()) if mask.any() else float("nan")

    new = ~known
    return TestScores(
        lpd_known=mean_of(lpd, known), lpd_new=mean_of(lpd, new),
        rmse_known=float(np.sqrt(mean_of(squared_error, known))) if known.any() else float("nan"),
        rmse_new=float(np.sqrt(mean_of(squared_error, new))) if new.any() else float("nan"),
        n_known=int(known.sum()), n_new=int(new.sum()),
    )


def score_fit(fit: FitResult, test: ModelData, known: np.ndarray) -> TestScores:
    """Scores of a fitted PyMC model on test houses (never used for fitting)."""
    mu = linear_predictor(fit, test.county_idx, test.floor)
    return score_predictions(mu, draws_array(fit.idata, "sigma_y"), test.y, known)
