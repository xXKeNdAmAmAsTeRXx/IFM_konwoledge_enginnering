from dataclasses import dataclass
from enum import Enum


class DataPurpose(Enum):
    """What a set of houses may be used for. Training code rejects Test."""

    Train = "train"
    Test = "test"


@dataclass(frozen=True)
class House:
    id: int
    county: str  # county code
    floor: int  # 0 = reference level (basement), 1 = other level (ground floor)
    radon: float  # pCi/L, >= 0


@dataclass
class HouseData:
    purpose: DataPurpose
    houses: list[House]
