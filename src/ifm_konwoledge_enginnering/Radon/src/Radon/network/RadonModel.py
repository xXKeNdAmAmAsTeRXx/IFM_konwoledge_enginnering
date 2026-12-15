import time

import numpy as np
import pymc as pm
import pytensor.tensor as pt

from Radon.algorithms.guards import require_train_data
from Radon.models.fit_result import FitResult
from Radon.models.model_data import ModelData
from Radon.models.priors import WEAK_PRIORS, PriorConfig


class RadonModel:
    """A PyMC model of radon (M0-M2) built from training ModelData.

    Build with a factory method, then `sample_prior` (prior predictive) or `sample`.
    The county dimension always holds ALL counties of the state, also those without houses.
    """

    def __init__(self, name: str, model: pm.Model, data: ModelData, priors: PriorConfig,
                 varying_slopes: bool = False):
        self.name = name
        self.varying_slopes = varying_slopes
        self.model = model
        self.data = data
        self.priors = priors

    @staticmethod
    def _coords(data: ModelData) -> dict:
        return {"county": data.county_codes, "house": np.arange(len(data.y))}

    @classmethod
    def build_pooled(cls, data: ModelData, priors: PriorConfig = WEAK_PRIORS) -> "RadonModel":
        """M0, complete pooling: y_i ~ N(a + beta x_i, sigma_y^2)."""
        with pm.Model(coords=cls._coords(data)) as model:
            a = pm.Normal("a", priors.intercept_mean, priors.intercept_sd)
            beta = pm.Normal("beta", 0, priors.beta_sd)
            sigma_y = pm.HalfNormal("sigma_y", priors.sigma_y_sd)
            pm.Normal("y", a + beta * data.floor, sigma_y, observed=data.y, dims="house")
        return cls("M0", model, data, priors)

    @classmethod
    def build_unpooled(cls, data: ModelData, priors: PriorConfig = WEAK_PRIORS) -> "RadonModel":
        """M1, no pooling: a_j ~ N(intercept_mean, intercept_sd^2) independently (fixed prior)."""
        with pm.Model(coords=cls._coords(data)) as model:
            a = pm.Normal("a", priors.intercept_mean, priors.intercept_sd, dims="county")
            beta = pm.Normal("beta", 0, priors.beta_sd)
            sigma_y = pm.HalfNormal("sigma_y", priors.sigma_y_sd)
            pm.Normal("y", a[data.county_idx] + beta * data.floor, sigma_y,
                      observed=data.y, dims="house")
        return cls("M1", model, data, priors)

    @classmethod
    def build_partial(
        cls, data: ModelData, priors: PriorConfig = WEAK_PRIORS, centered: bool = False
    ) -> "RadonModel":
        """M2, partial pooling: a_j ~ N(mu_a, sigma_a^2) with mu_a and sigma_a estimated.

        centered=True samples a_j directly; centered=False uses a_j = mu_a + sigma_a z_j,
        z_j ~ N(0, 1) (non-centered). Both describe the same model.
        """
        with pm.Model(coords=cls._coords(data)) as model:
            mu_a = pm.Normal("mu_a", priors.intercept_mean, priors.intercept_sd)
            sigma_a = pm.HalfNormal("sigma_a", priors.sigma_a_sd)
            if centered:
                a = pm.Normal("a", mu_a, sigma_a, dims="county")
            else:
                z = pm.Normal("z", 0, 1, dims="county")
                a = pm.Deterministic("a", mu_a + sigma_a * z, dims="county")
            beta = pm.Normal("beta", 0, priors.beta_sd)
            sigma_y = pm.HalfNormal("sigma_y", priors.sigma_y_sd)
            pm.Normal("y", a[data.county_idx] + beta * data.floor, sigma_y,
                      observed=data.y, dims="house")
        return cls("M2 scentrowany" if centered else "M2 niescentrowany", model, data, priors)

    @classmethod
    def build_uranium(
        cls, data: ModelData, priors: PriorConfig = WEAK_PRIORS, centered: bool = False
    ) -> "RadonModel":
        """M3: a_j ~ N(g0 + g1 u_j, sigma_a^2), u_j = log uranium of the county."""
        with pm.Model(coords=cls._coords(data)) as model:
            g0 = pm.Normal("g0", priors.intercept_mean, priors.intercept_sd)
            g1 = pm.Normal("g1", 0, priors.slope_sd)
            beta = pm.Normal("beta", 0, priors.beta_sd)
            sigma_a = pm.HalfNormal("sigma_a", priors.sigma_a_sd)
            if centered:
                a = pm.Normal("a", g0 + g1 * data.u, sigma_a, dims="county")
            else:
                z = pm.Normal("z", 0, 1, dims="county")
                a = pm.Deterministic("a", g0 + g1 * data.u + sigma_a * z, dims="county")
            sigma_y = pm.HalfNormal("sigma_y", priors.sigma_y_sd)
            pm.Normal("y", a[data.county_idx] + beta * data.floor, sigma_y,
                      observed=data.y, dims="house")
        return cls("M3 scentrowany" if centered else "M3 niescentrowany", model, data, priors)

    @classmethod
    def build_varying_slopes(cls, data: ModelData, priors: PriorConfig = WEAK_PRIORS) -> "RadonModel":
        """M4: M3 with a county-specific floor effect b_j correlated with a_j (LKJ, non-centered).

        (a_j, b_j) = (g0 + g1 u_j, beta) + L z_j, z_j ~ N(0, I), L the Cholesky factor of Sigma.
        Results: chol_stds = (sigma_a, sigma_b), chol_corr[0, 1] = correlation r_ab.
        """
        coords = cls._coords(data) | {"effect": ["a", "beta"]}
        with pm.Model(coords=coords) as model:
            g0 = pm.Normal("g0", priors.intercept_mean, priors.intercept_sd)
            g1 = pm.Normal("g1", 0, priors.slope_sd)
            beta = pm.Normal("beta", 0, priors.beta_sd)
            sigma_y = pm.HalfNormal("sigma_y", priors.sigma_y_sd)
            chol, corr, sds = pm.LKJCholeskyCov(
                "chol", n=2, eta=2, sd_dist=pm.HalfNormal.dist(priors.sigma_a_sd, shape=2),
                compute_corr=True)
            z = pm.Normal("z", 0, 1, dims=("county", "effect"))
            dev = pt.dot(z, chol.T)  # rows ~ N(0, Sigma)
            a = pm.Deterministic("a", g0 + g1 * data.u + dev[:, 0], dims="county")
            b = pm.Deterministic("b", beta + dev[:, 1], dims="county")
            pm.Normal("y", a[data.county_idx] + b[data.county_idx] * data.floor, sigma_y,
                      observed=data.y, dims="house")
        return cls("M4", model, data, priors, varying_slopes=True)

    @classmethod
    def build_bym2(
        cls,
        data: ModelData,
        W: np.ndarray,
        scale: float,
        priors: PriorConfig = WEAK_PRIORS,
        use_uranium: bool = True,
        pure_icar: bool = False,
    ) -> "RadonModel":
        """Spatial county effect: a_j = g0 [+ g1 u_j] + b_j with b a BYM2 (or pure ICAR) effect.

        BYM2: b = sigma_b * (sqrt(rho / s) * phi + sqrt(1 - rho) * theta), phi ~ ICAR(W),
        theta ~ N(0, 1), s = ICAR scaling factor of the graph W, rho = share of spatial variance.
        pure_icar=True fixes rho = 1: b = sigma_b * phi / sqrt(s). W must be connected and
        cover ALL counties (also those without houses).
        """
        name = "ICAR" if pure_icar else ("BYM2" if use_uranium else "BYM2 bez uranu")
        with pm.Model(coords=cls._coords(data)) as model:
            g0 = pm.Normal("g0", priors.intercept_mean, priors.intercept_sd)
            trend = g0
            if use_uranium:
                g1 = pm.Normal("g1", 0, priors.slope_sd)
                trend = g0 + g1 * data.u
            beta = pm.Normal("beta", 0, priors.beta_sd)
            sigma_y = pm.HalfNormal("sigma_y", priors.sigma_y_sd)
            sigma_b = pm.HalfNormal("sigma_b", priors.sigma_a_sd)
            phi = pm.ICAR("phi", W=W, dims="county")  # sigma = 1: non-centered
            if pure_icar:
                b = sigma_b * phi / np.sqrt(scale)
            else:
                rho = pm.Beta("rho", priors.rho_alpha, priors.rho_beta)
                theta = pm.Normal("theta", 0, 1, dims="county")
                b = sigma_b * (pt.sqrt(rho / scale) * phi + pt.sqrt(1 - rho) * theta)
            b = pm.Deterministic("b", b, dims="county")
            a = pm.Deterministic("a", trend + b, dims="county")
            pm.Normal("y", a[data.county_idx] + beta * data.floor, sigma_y,
                      observed=data.y, dims="house")
        return cls(name, model, data, priors)

    def sample_prior(self, draws: int = 1000, seed: int = 2026):
        """Prior predictive draws (group `prior` holds the parameters)."""
        with self.model:
            return pm.sample_prior_predictive(draws=draws, random_seed=seed)

    def sample(self, draws: int = 1000, tune: int = 1000, chains: int = 4,
               target_accept: float = 0.9, seed: int = 2026, progressbar: bool = True) -> FitResult:
        """NUTS posterior sample plus log-likelihood (for LOO). Refuses non-training data."""
        require_train_data(self.data)
        with self.model:
            start = time.perf_counter()
            idata = pm.sample(draws=draws, tune=tune, chains=chains, target_accept=target_accept,
                              random_seed=seed, progressbar=progressbar)
            seconds = time.perf_counter() - start
            pm.compute_log_likelihood(idata)
        return FitResult(self.name, idata, seconds, draws, chains, target_accept, seed,
                         self.varying_slopes)
