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


def county_loo_idata(idata, county_of_house):
    """Copy of `idata` whose log-likelihood is summed over the houses of each county.

    PSIS-LOO on this object leaves out a whole county at a time:
    elpd = sum_j log p(y_(j) | y_(-j)). county_of_house: county code of every training house.
    """
    import xarray as xr

    ll = idata.log_likelihood["y"].assign_coords(county=("house", np.asarray(county_of_house)))
    idata_c = idata.copy()
    idata_c["log_likelihood"] = xr.DataTree(xr.Dataset({"y": ll.groupby("county").sum()}))
    return idata_c
