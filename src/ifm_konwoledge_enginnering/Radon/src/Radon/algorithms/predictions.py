import numpy as np
from scipy.stats import norm

from Radon.algorithms.posterior_summary import draws_array, interval89
from Radon.models.county_risk import CountyRisk
from Radon.models.fit_result import FitResult


def linear_predictor(fit: FitResult, county_idx: np.ndarray, floor: np.ndarray) -> np.ndarray:
    """Posterior draws of the mean of y for given houses, shape (S, n_houses).

    mu_i = a_{j(i)} + beta x_i; M0 has one scalar a, M4 has a county-specific slope b_j.
    Counties without training data work too: their a_j (and b_j) are posterior draws of the
    prior predictive for a new county, which the model produces for free.
    """
    a = draws_array(fit.idata, "a")
    a_idx = county_idx
    if a.ndim == 1:
        a, a_idx = a[:, None], np.zeros_like(county_idx)
    slope = draws_array(fit.idata, "b" if fit.varying_slopes else "beta")
    s_idx = county_idx
    if slope.ndim == 1:
        slope, s_idx = slope[:, None], np.zeros_like(county_idx)
    return a[:, a_idx] + slope[:, s_idx] * floor[None, :]


def posterior_predictive_y(mu: np.ndarray, sigma_y: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Replicated log-concentrations y_rep ~ N(mu, sigma_y^2), one per draw and house."""
    return rng.normal(mu, np.asarray(sigma_y)[:, None])


def share_above(y_rep: np.ndarray, floor: np.ndarray, action_level: float) -> tuple[np.ndarray, np.ndarray]:
    """Test statistic per draw: share of houses with R >= action level (basement, ground floor)."""
    above = y_rep >= np.log(action_level)
    return above[:, floor == 0].mean(axis=1), above[:, floor == 1].mean(axis=1)


def predictive_p_value(replicated: np.ndarray, observed: float) -> float:
    """Posterior predictive p-value P(T_rep >= T_obs); values near 0 or 1 signal misfit."""
    return float(np.mean(replicated >= observed))


def county_risk_table(
    a: np.ndarray,
    slope: np.ndarray,
    sigma_y: np.ndarray,
    codes: list[str],
    names: dict[str, str],
    n_train: np.ndarray,
    action_level: float,
) -> list[CountyRisk]:
    """Per-county basement geometric mean and exceedance probabilities for a NEW house.

    a: (S, J) county intercepts; slope: (S,) common floor effect or (S, J) county-specific;
    sigma_y: (S,). Everything is computed per draw; P = 1 - Phi((log R0 - a_j - beta x) / sigma_y)
    is averaged over draws (predictive probability) and its 89% interval is reported too.
    """
    threshold = np.log(action_level)
    slope = slope[:, None] if slope.ndim == 1 else slope
    sd = np.asarray(sigma_y)[:, None]
    geo = np.exp(a)
    p_basement = norm.sf((threshold - a) / sd)
    p_ground = norm.sf((threshold - a - slope) / sd)
    g_lo, g_med, g_hi = interval89(geo)
    b_lo, _, b_hi = interval89(p_basement)
    r_lo, _, r_hi = interval89(p_ground)
    pb, pg = p_basement.mean(axis=0), p_ground.mean(axis=0)
    return [
        CountyRisk(
            code=code, name=names[code], n_train=int(n_train[j]),
            geo_mean=float(g_med[j]), geo_mean_lo=float(g_lo[j]), geo_mean_hi=float(g_hi[j]),
            p_basement=float(pb[j]), p_basement_lo=float(b_lo[j]), p_basement_hi=float(b_hi[j]),
            p_ground=float(pg[j]), p_ground_lo=float(r_lo[j]), p_ground_hi=float(r_hi[j]),
        )
        for j, code in enumerate(codes)
    ]
