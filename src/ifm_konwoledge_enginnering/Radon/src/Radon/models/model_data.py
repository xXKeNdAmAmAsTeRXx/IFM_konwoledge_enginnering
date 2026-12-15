from dataclasses import dataclass

import numpy as np

from Radon.models.house import DataPurpose


@dataclass
class ModelData:
    """Arrays ready for a PyMC model (see the code block "Model M3 w PyMC")."""

    purpose: DataPurpose
    county_codes: list[str]  # all counties, defines the `county` dimension
    county_idx: np.ndarray  # (n_houses,) index of the county of each house
    floor: np.ndarray  # (n_houses,) 0 = basement, 1 = ground floor
    radon: np.ndarray  # (n_houses,) pCi/L
    y: np.ndarray  # (n_houses,) log(max(radon, min_value))
    u: np.ndarray  # (n_counties,) log of soil uranium
