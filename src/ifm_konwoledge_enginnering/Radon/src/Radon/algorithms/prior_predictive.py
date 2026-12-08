import numpy as np
from scipy.stats import norm

from Radon.models.prior_predictive import PriorPredictiveStats


def _mean_over(p_above: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Per-draw mean over the houses in `mask`; NaN (without a warning) if there are none."""
    if not mask.any():
        return np.full(p_above.shape[0], np.nan)
    return p_above[:, mask].mean(axis=1)


def prior_predictive_stats(
    a: np.ndarray,
    beta: np.ndarray,
    sigma_y: np.ndarray,
    county_idx: np.ndarray,
    floor: np.ndarray,
    action_level: float,
) -> PriorPredictiveStats:
    """Prior predictive quantities in interpretable units from S prior draws.

    a: (S,) for a pooled model or (S, J) county intercepts (basement level, log scale).
    beta, sigma_y: (S,). county_idx, floor: the real design (one entry per house).
    The share of houses above the action level is the mean of P(y_i > log action level)
    over houses, computed for every draw separately (no simulation noise).
    """
    a = np.asarray(a, dtype=float)
    beta = np.asarray(beta, dtype=float)
    sigma_y = np.asarray(sigma_y, dtype=float)
    if a.ndim == 1:
        a = a[:, None]
        county_idx = np.zeros_like(county_idx)
    mu = a[:, county_idx] + beta[:, None] * floor[None, :]  # (S, N)
    p_above = norm.sf((np.log(action_level) - mu) / sigma_y[:, None])
    basement = floor == 0
    geo = np.exp(a)
    return PriorPredictiveStats(
        geo_mean=geo,
        ratio_max_min=geo.max(axis=1) / geo.min(axis=1),
        floor_ratio=np.exp(beta),
        share_above_basement=_mean_over(p_above, basement),
        share_above_ground=_mean_over(p_above, ~basement),
    )


def simulate_prior_draws(
    kind: str, priors, n_counties: int, draws: int, rng: np.random.Generator
) -> dict[str, np.ndarray]:
    """Draw (a, beta, sigma_y) from the priors of M0, M1, M2 with plain numpy.

    Cross-check for pm.sample_prior_predictive: same priors, no PyMC. kind: "M0", "M1", "M2".
    """
    beta = rng.normal(0.0, priors.beta_sd, draws)
    sigma_y = np.abs(rng.normal(0.0, priors.sigma_y_sd, draws))
    mean, sd = priors.intercept_mean, priors.intercept_sd
    if kind == "M0":
        a = rng.normal(mean, sd, draws)
    elif kind == "M1":
        a = rng.normal(mean, sd, (draws, n_counties))
    elif kind == "M2":
        mu_a = rng.normal(mean, sd, draws)
        sigma_a = np.abs(rng.normal(0.0, priors.sigma_a_sd, draws))
        a = mu_a[:, None] + sigma_a[:, None] * rng.normal(size=(draws, n_counties))
    else:
        raise ValueError(f"nieznany model: {kind!r} (oczekiwano M0, M1 albo M2)")
    return {"a": a, "beta": beta, "sigma_y": sigma_y}


def summarize_prior_stats(stats: PriorPredictiveStats) -> list[tuple[str, str]]:
    """Rows (label, "median [5.5%; 94.5%]") for the report table of prior predictive checks."""

    def q(x):
        lo, med, hi = np.quantile(x, [0.055, 0.5, 0.945])
        return f"{med:.3g} [{lo:.3g}; {hi:.3g}]"

    geo = stats.geo_mean.ravel()
    return [
        ("średnia geometryczna hrabstwa, piwnica [pCi/L]", q(geo)),
        ("P(średnia geometryczna hrabstwa > 100 pCi/L)", f"{np.mean(geo > 100):.3f}"),
        ("P(średnia geometryczna hrabstwa < 0,1 pCi/L)", f"{np.mean(geo < 0.1):.3f}"),
        ("odsetek domów > 4 pCi/L, piwnica", q(stats.share_above_basement)),
        ("odsetek domów > 4 pCi/L, parter", q(stats.share_above_ground)),
        ("największa / najmniejsza średnia geometryczna w stanie", q(stats.ratio_max_min)),
        ("stosunek stężeń parter / piwnica", q(stats.floor_ratio)),
    ]
