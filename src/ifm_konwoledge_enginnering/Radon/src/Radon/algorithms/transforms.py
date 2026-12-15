import numpy as np

from Radon.models.dataset import Dataset
from Radon.models.house import HouseData
from Radon.models.model_data import ModelData


def build_model_data(dataset: Dataset, house_data: HouseData) -> ModelData:
    """Arrays for PyMC: county index, floor 0/1, y = log(max(R, min_value)), u = log(uranium).

    The county dimension holds ALL counties of the state, also those without measurements.
    """
    codes = [c.code for c in dataset.counties]
    index = {code: i for i, code in enumerate(codes)}
    radon = np.array([h.radon for h in house_data.houses], dtype=float)
    return ModelData(
        purpose=house_data.purpose,
        county_codes=codes,
        county_idx=np.array([index[h.county] for h in house_data.houses], dtype=int),
        floor=np.array([h.floor for h in house_data.houses], dtype=int),
        radon=radon,
        y=np.log(np.maximum(radon, dataset.description.min_value)),
        u=np.log([c.uranium for c in dataset.counties]),
    )
