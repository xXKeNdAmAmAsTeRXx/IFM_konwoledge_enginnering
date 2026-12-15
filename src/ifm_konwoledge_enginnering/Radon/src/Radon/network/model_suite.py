from Radon.models.fit_result import FitResult
from Radon.models.model_data import ModelData
from Radon.models.priors import WEAK_PRIORS, PriorConfig
from Radon.network.RadonModel import RadonModel

MODEL_NAMES = ("M0", "M1", "M2", "M3", "M4")

# Variables whose NUTS diagnostics are reported for each model.
DIAGNOSTIC_VARS = {
    "M0": ["a", "beta", "sigma_y"],
    "M1": ["a", "beta", "sigma_y"],
    "M2": ["mu_a", "sigma_a", "beta", "sigma_y", "a"],
    "M3": ["g0", "g1", "sigma_a", "beta", "sigma_y", "a"],
    "M4": ["g0", "g1", "beta", "sigma_y", "chol_stds", "a", "b"],
    "ICAR": ["g0", "g1", "beta", "sigma_b", "sigma_y", "a"],
    "BYM2": ["g0", "g1", "beta", "sigma_b", "rho", "sigma_y", "a"],
    "BYM2 bez uranu": ["g0", "beta", "sigma_b", "rho", "sigma_y", "a"],
}


def fit_model_suite(
    train: ModelData,
    priors: PriorConfig = WEAK_PRIORS,
    seed: int = 2026,
    progressbar: bool = True,
    names: tuple[str, ...] = MODEL_NAMES,
) -> dict[str, FitResult]:
    """Fit the chosen models of M0-M4 (non-centered where it matters), same priors and seed.

    M4 uses target_accept 0.95, the other models 0.9.
    """
    builders = {
        "M0": lambda: RadonModel.build_pooled(train, priors),
        "M1": lambda: RadonModel.build_unpooled(train, priors),
        "M2": lambda: RadonModel.build_partial(train, priors, centered=False),
        "M3": lambda: RadonModel.build_uranium(train, priors, centered=False),
        "M4": lambda: RadonModel.build_varying_slopes(train, priors),
    }
    return {
        name: builders[name]().sample(
            seed=seed, target_accept=0.95 if name == "M4" else 0.9, progressbar=progressbar)
        for name in names
    }


SPATIAL_NAMES = ("ICAR", "BYM2", "BYM2 bez uranu")


def fit_spatial_suite(
    train: ModelData,
    W,
    scale: float,
    priors: PriorConfig = WEAK_PRIORS,
    seed: int = 2026,
    progressbar: bool = True,
    names: tuple[str, ...] = SPATIAL_NAMES,
    target_accept: float = 0.95,
) -> dict[str, FitResult]:
    """Fit the spatial models (pure ICAR, BYM2, BYM2 without uranium) with target_accept 0.95."""
    builders = {
        "ICAR": lambda: RadonModel.build_bym2(train, W, scale, priors, use_uranium=True, pure_icar=True),
        "BYM2": lambda: RadonModel.build_bym2(train, W, scale, priors, use_uranium=True),
        "BYM2 bez uranu": lambda: RadonModel.build_bym2(train, W, scale, priors, use_uranium=False),
    }
    return {
        name: builders[name]().sample(seed=seed, target_accept=target_accept, progressbar=progressbar)
        for name in names
    }
