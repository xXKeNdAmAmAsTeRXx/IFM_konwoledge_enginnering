from dataclasses import dataclass
from typing import Any


@dataclass
class FitResult:
    """Posterior sample of one model together with the sampling setup and wall time."""

    name: str
    idata: Any  # ArviZ InferenceData / DataTree
    seconds: float
    draws: int
    chains: int
    target_accept: float
    seed: int
    varying_slopes: bool = False  # True for M4: the floor effect is the per-county variable `b`
