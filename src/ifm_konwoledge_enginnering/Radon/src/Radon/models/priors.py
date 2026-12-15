from dataclasses import dataclass


@dataclass(frozen=True)
class PriorConfig:
    """Priors of M0-M2 (log scale). Intercept-like parameters share one Normal prior.

    a (M0), mu_a (M2), gamma_0 (M3, M4) and every a_j of M1 ~ Normal(intercept_mean, intercept_sd);
    beta ~ Normal(0, beta_sd); sigma_a ~ HalfNormal(sigma_a_sd); sigma_y ~ HalfNormal(sigma_y_sd).
    In BYM2 the county-effect scale sigma_b ~ HalfNormal(sigma_a_sd).
    """

    name: str
    intercept_mean: float
    intercept_sd: float
    beta_sd: float
    sigma_a_sd: float
    sigma_y_sd: float
    slope_sd: float = 1.0  # gamma_1 ~ Normal(0, slope_sd) in M3/M4 (uranium slope)
    rho_alpha: float = 0.5  # BYM2: rho ~ Beta(rho_alpha, rho_beta), share of spatial variance
    rho_beta: float = 0.5


# Weakly informative: median geometric mean exp(1) = 2.7 pCi/L, 89% within about 0.5-13.5.
WEAK_PRIORS = PriorConfig("słabo informacyjne", 1.0, 1.0, 1.0, 0.5, 1.0)
# "Non-informative" N(0, 10^2) and N+(0, 10^2): look harmless, but imply absurd concentrations.
VAGUE_PRIORS = PriorConfig("N(0, 10^2)", 0.0, 10.0, 10.0, 10.0, 10.0, 10.0)
