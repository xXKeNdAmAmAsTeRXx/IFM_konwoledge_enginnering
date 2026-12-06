from dataclasses import dataclass


@dataclass(frozen=True)
class County:
    """One row of hrabstwa.csv. Row order in the file is the county numbering."""

    code: str  # 5-digit FIPS code, e.g. "42003"
    name: str
    lon: float  # degrees
    lat: float  # degrees
    area: float  # km^2
    uranium: float  # ppm, strictly positive
