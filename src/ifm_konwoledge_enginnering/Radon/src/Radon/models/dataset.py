from dataclasses import dataclass

from Radon.models.county import County
from Radon.models.description import Description
from Radon.models.house import HouseData


@dataclass
class Dataset:
    """Everything loaded from one dataset directory (validated by the parsers)."""

    description: Description
    counties: list[County]  # all counties of the state, in file order
    train: HouseData
    test: HouseData
    neighbor_pairs: list[tuple[str, str]]  # each pair of neighbouring counties once
    boundaries: dict[str, dict]  # county code -> GeoJSON geometry
