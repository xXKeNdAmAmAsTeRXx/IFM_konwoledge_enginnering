from dataclasses import dataclass

import numpy as np


@dataclass
class PriorPredictiveStats:
    """Quantities of prior predictive checks, one value per prior draw (S draws)."""

    geo_mean: np.ndarray  # (S, J) county geometric mean in the basement [pCi/L]
    ratio_max_min: np.ndarray  # (S,) largest / smallest county geometric mean in the state
    floor_ratio: np.ndarray  # (S,) ground floor / basement concentration, exp(beta)
    share_above_basement: np.ndarray  # (S,) share of basement houses with R > action level
    share_above_ground: np.ndarray  # (S,) the same for ground-floor houses
