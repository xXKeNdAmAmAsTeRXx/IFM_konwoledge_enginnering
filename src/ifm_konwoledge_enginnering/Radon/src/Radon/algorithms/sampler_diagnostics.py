import numpy as np

from Radon.models.fit_result import FitResult


def n_divergences(idata) -> int:
    """Number of divergent transitions after tuning, summed over chains."""
    return int(np.asarray(idata.sample_stats["diverging"].values).sum())


def diagnostics_table(idata, var_names):
    """az.summary(kind="diagnostics") without rounding (ArviZ 1.x rounds to 2 digits by default)."""
    import arviz as az

    return az.summary(idata, var_names=list(var_names), kind="diagnostics", round_to="none")


def _column(table, key: str) -> str:
    """Find the column whose name contains `key` (e.g. "ess_bulk"); names differ between versions."""
    for column in table.columns:
        if key in str(column).lower().replace(" ", "_"):
            return column
    raise KeyError(f"brak kolumny '{key}' w {list(table.columns)}")


def diagnostics_row(fit: FitResult, scalar: str = "sigma_a", vector: str = "a") -> dict:
    """One row of the comparison table: divergences, R-hat, ESS of sigma_a and min ESS of a_j, time."""
    table = diagnostics_table(fit.idata, [scalar, vector])
    ess_bulk, ess_tail, r_hat = _column(table, "ess_bulk"), _column(table, "ess_tail"), _column(table, "r_hat")
    sigma = table.loc[scalar]
    vec = table.drop(index=scalar)
    return {
        "model": fit.name,
        "seed": fit.seed,
        "divergences": n_divergences(fit.idata),
        "max_r_hat": float(table[r_hat].max()),
        f"ess_bulk_{scalar}": float(sigma[ess_bulk]),
        f"ess_tail_{scalar}": float(sigma[ess_tail]),
        f"min_ess_bulk_{vector}": float(vec[ess_bulk].min()),
        "seconds": fit.seconds,
        f"ess_per_second_{scalar}": float(sigma[ess_bulk]) / fit.seconds,
    }


def quick_diagnostics(fit: FitResult, var_names) -> dict:
    """Divergences, worst R-hat, smallest ESS (bulk and tail) over the given variables."""
    table = diagnostics_table(fit.idata, var_names)
    r_hat, bulk, tail = _column(table, "r_hat"), _column(table, "ess_bulk"), _column(table, "ess_tail")
    return {
        "model": fit.name,
        "divergences": n_divergences(fit.idata),
        "max_r_hat": float(np.nanmax(table[r_hat].to_numpy(dtype=float))),
        "min_ess_bulk": float(np.nanmin(table[bulk].to_numpy(dtype=float))),
        "min_ess_tail": float(np.nanmin(table[tail].to_numpy(dtype=float))),
        "seconds": fit.seconds,
    }

def parameter_table(idata, var_names):
    """Scalar parameters in one table: median, 89% interval (5.5%, 94.5%), ESS and R-hat.

    Median and interval come from our own quantiles (the assignment asks for 89%, ArviZ's
    default interval differs); ESS and R-hat come from ArviZ. Scalar variables only.
    """
    import pandas as pd

    from Radon.algorithms.posterior_summary import interval89, posterior_array

    diag = diagnostics_table(idata, var_names)
    ess_bulk, ess_tail, r_hat = _column(diag, "ess_bulk"), _column(diag, "ess_tail"), _column(diag, "r_hat")
    rows = {}
    for name in var_names:
        lo, med, hi = interval89(posterior_array(idata, name))
        rows[name] = {
            "mediana": float(med), "5,5%": float(lo), "94,5%": float(hi),
            "ESS bulk": float(diag.loc[name, ess_bulk]), "ESS tail": float(diag.loc[name, ess_tail]),
            "R-hat": float(diag.loc[name, r_hat]),
        }
    return pd.DataFrame(rows).T
