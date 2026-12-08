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
}


def fit_model_suite(
    train: ModelData,
    priors: PriorConfig = WEAK_PRIORS,
    seed: int = 2026,
    progressbar: bool = True,
) -> dict[str, FitResult]:
    """Fit M0-M4 (non-centered where it matters) with the same priors and seed.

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
        for name in MODEL_NAMES
    }
