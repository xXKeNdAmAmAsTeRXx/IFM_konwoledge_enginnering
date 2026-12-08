import numpy as np


def draws_array(idata, name: str, group: str = "posterior") -> np.ndarray:
    """Draws of one variable as an array (n_chains * n_draws, ...); group: posterior or prior."""
    values = np.asarray(getattr(idata, group)[name].values)  # (chain, draw, ...)
    return values.reshape((-1,) + values.shape[2:])


def posterior_array(idata, name: str) -> np.ndarray:
    return draws_array(idata, name, "posterior")


def interval89(samples: np.ndarray, axis: int = 0) -> np.ndarray:
    """(5.5%, median, 94.5%) quantiles along `axis`: median and 89% interval."""
    return np.quantile(samples, [0.055, 0.5, 0.945], axis=axis)


def variance_components(sigma_a: np.ndarray, sigma_y: np.ndarray):
    """ICC = sa^2 / (sa^2 + sy^2) and n* = sy^2 / sa^2, computed for every draw."""
    sa2, sy2 = np.asarray(sigma_a) ** 2, np.asarray(sigma_y) ** 2
    return sa2 / (sa2 + sy2), sy2 / sa2


def data_weight(n_j: np.ndarray, n_star: np.ndarray) -> np.ndarray:
    """Weight of county data in the partial-pooling estimate, w_j = n_j / (n_j + n*).

    n_star: (S,) draws; n_j: (J,) house counts. Returns (S, J). The estimate is
    w_j * ybar_j + (1 - w_j) * (state mean), so 1 - w_j is the shrinkage.
    """
    n_j = np.asarray(n_j, dtype=float)[None, :]
    n_star = np.asarray(n_star, dtype=float)[:, None]
    return n_j / (n_j + n_star)


def explained_variance_share(sigma_base: np.ndarray, sigma_with: np.ndarray) -> np.ndarray:
    """1 - sigma_with^2 / sigma_base^2: share of between-county variance explained by a predictor.

    Draws of the two models are paired by index (they are independent posteriors, so any
    pairing is valid); the longer array is truncated.
    """
    n = min(len(sigma_base), len(sigma_with))
    return 1.0 - (np.asarray(sigma_with)[:n] / np.asarray(sigma_base)[:n]) ** 2
