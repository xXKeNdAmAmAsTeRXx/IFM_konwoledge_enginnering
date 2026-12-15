import itertools

import numpy as np

from Radon.algorithms.graph import is_connected
from Radon.models.moran_result import MoranResult


def _check(W: np.ndarray) -> float:
    s0 = float(W.sum())
    if s0 == 0:
        raise ValueError("macierz sąsiedztwa bez żadnej pary sąsiadów: indeks Morana nie jest określony")
    return s0


def morans_i(x: np.ndarray, W: np.ndarray) -> float:
    """I = n / S0 * sum_ij w_ij z_i z_j / sum_i z_i^2, with z = x - mean(x)."""
    x = np.asarray(x, dtype=float)
    s0 = _check(W)
    z = x - x.mean()
    denom = float(z @ z)
    if denom == 0:
        raise ValueError("wszystkie wartości są równe: indeks Morana nie jest określony")
    return len(x) / s0 * float(z @ W @ z) / denom


def moran_permutation_test(
    x: np.ndarray, W: np.ndarray, n_perm: int = 999, rng: np.random.Generator | None = None
) -> MoranResult:
    """One-sided permutation test of Moran's I.

    Under H0 every arrangement of the values over the counties is equally likely, so we
    permute the deviations z (mean and sum of squares do not change) and keep W fixed.
    p = (1 + #{I_perm >= I_obs}) / (1 + n_perm); ties are counted with a 1e-12 tolerance.
    """
    rng = np.random.default_rng() if rng is None else rng
    x = np.asarray(x, dtype=float)
    n, s0 = len(x), _check(W)
    z = x - x.mean()
    denom = float(z @ z)
    if denom == 0:
        raise ValueError("wszystkie wartości są równe: indeks Morana nie jest określony")
    i_obs = n / s0 * float(z @ W @ z) / denom
    at_least = 0
    for _ in range(n_perm):
        z_perm = rng.permutation(z)
        if n / s0 * float(z_perm @ W @ z_perm) / denom >= i_obs - 1e-12:
            at_least += 1
    return MoranResult(i_obs, -1.0 / (n - 1), (1 + at_least) / (1 + n_perm), n, n_perm)


def moran_exact_p_value(x: np.ndarray, W: np.ndarray) -> float:
    """Exact one-sided p-value by enumerating all n! permutations (only for n <= 9, for tests)."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n > 9:
        raise ValueError("pełne wyliczenie permutacji tylko dla n <= 9")
    i_obs = morans_i(x, W)
    hits = sum(morans_i(x[list(p)], W) >= i_obs - 1e-12 for p in itertools.permutations(range(n)))
    return hits / _factorial(n)


def _factorial(n: int) -> int:
    out = 1
    for k in range(2, n + 1):
        out *= k
    return out


def moran_posterior(draws: np.ndarray, W: np.ndarray) -> np.ndarray:
    """Moran's I of every posterior draw (rows of `draws`, shape (S, n)); no permutations needed."""
    draws = np.asarray(draws, dtype=float)
    s0 = _check(W)
    z = draws - draws.mean(axis=1, keepdims=True)
    numerator = np.einsum("si,ij,sj->s", z, W, z)
    return draws.shape[1] / s0 * numerator / (z ** 2).sum(axis=1)


def icar_precision(W: np.ndarray) -> np.ndarray:
    """ICAR precision matrix Q = D - W."""
    return np.diag(W.sum(axis=1)) - W


def icar_covariance(W: np.ndarray) -> np.ndarray:
    """Pseudo-inverse Q+ of Q = D - W: ICAR covariance under the sum-to-zero constraint.

    Uses the eigendecomposition and drops the single zero eigenvalue (constant vector);
    np.linalg.pinv without `hermitian=True` would keep it as ~1e-15 and return huge values.
    """
    if not is_connected(W):
        raise ValueError("graf sąsiedztwa nie jest spójny: ICAR i współczynnik s wymagają grafu spójnego")
    values, vectors = np.linalg.eigh(icar_precision(W))
    keep = np.arange(len(values)) >= 1  # eigenvalues are ascending, the first one is 0
    if values[1] <= 1e-9 * values[-1]:
        raise ValueError("więcej niż jedna zerowa wartość własna: graf nie jest spójny")
    return (vectors[:, keep] / values[keep]) @ vectors[:, keep].T


def icar_scaling_factor(W: np.ndarray) -> float:
    """BYM2 scaling s = geometric mean of the marginal variances of ICAR (diagonal of Q+)."""
    return float(np.exp(np.mean(np.log(np.diag(icar_covariance(W))))))


def neighbor_mean(W: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Mean of `values` over the neighbours of every county (NaN for a county without neighbours)."""
    d = W.sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(d > 0, (W @ values) / d, np.nan)


def posterior_correlation(draws: np.ndarray, fixed: np.ndarray, mask: np.ndarray | None = None) -> np.ndarray:
    """Pearson correlation across counties between each posterior draw (S, J) and a fixed vector (J,)."""
    draws = np.asarray(draws, dtype=float)
    if mask is not None:
        draws, fixed = draws[:, mask], np.asarray(fixed)[mask]
    dc = draws - draws.mean(axis=1, keepdims=True)
    fc = np.asarray(fixed, dtype=float) - np.mean(fixed)
    return (dc @ fc) / np.sqrt((dc ** 2).sum(axis=1) * (fc @ fc))
