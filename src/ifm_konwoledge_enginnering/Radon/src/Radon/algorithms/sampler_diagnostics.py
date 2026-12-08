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
