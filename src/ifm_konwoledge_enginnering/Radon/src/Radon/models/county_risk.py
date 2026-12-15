from dataclasses import dataclass


@dataclass(frozen=True)
class CountyRisk:
    """Per-county summary of the posterior (median [5.5%; 94.5%]) and exceedance probabilities.

    p_* is the posterior mean of P(new house > action level), the predictive probability;
    p_*_lo / p_*_hi give the 89% interval of that probability over posterior draws.
    """

    code: str
    name: str
    n_train: int
    geo_mean: float  # basement geometric mean [pCi/L], median over draws
    geo_mean_lo: float
    geo_mean_hi: float
    p_basement: float
    p_basement_lo: float
    p_basement_hi: float
    p_ground: float
    p_ground_lo: float
    p_ground_hi: float
