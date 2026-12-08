import numpy as np


def loo_compare(idatas: dict):
    """PSIS-LOO over houses for several models (same observations): az.compare, no rounding."""
    import arviz as az

    return az.compare(idatas, round_to="none")


def n_bad_pareto_k(idata, threshold: float = 0.7) -> int:
    """Number of observations with Pareto k-hat above the threshold (PSIS unreliable)."""
    import arviz as az

    loo = az.loo(idata, pointwise=True)
    return int((np.asarray(loo.pareto_k) > threshold).sum())
