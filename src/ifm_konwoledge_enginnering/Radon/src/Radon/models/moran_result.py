from dataclasses import dataclass


@dataclass(frozen=True)
class MoranResult:
    """Moran's I of one variable with a one-sided permutation test (H1: positive autocorrelation)."""

    i_obs: float
    expected: float  # E[I] = -1 / (n - 1) under no autocorrelation
    p_value: float  # (1 + #{I_perm >= I_obs}) / (1 + n_perm)
    n: int  # counties used
    n_perm: int
