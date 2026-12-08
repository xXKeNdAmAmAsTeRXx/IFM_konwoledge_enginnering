from dataclasses import dataclass


@dataclass(frozen=True)
class FloorSummary:
    level: str
    n: int
    share: float  # share of training houses
    geometric_mean: float  # exp(mean y), pCi/L
    share_above_action: float  # share of houses with R >= action level


@dataclass(frozen=True)
class CountyCountSummary:
    """Distribution of the number of training houses per county (counties with data)."""

    n_with_data: int
    minimum: int
    median: float
    maximum: int
    n_one_house: int
    n_at_most_three: int


@dataclass(frozen=True)
class DatasetSummary:
    n_train: int
    n_test: int
    n_test_new_counties: int
    n_counties: int
    n_with_train: int
    n_only_test: int
    n_without_data: int
    county_counts: CountyCountSummary
    floors: tuple[FloorSummary, FloorSummary]  # (basement, ground floor)


@dataclass(frozen=True)
class CountyMean:
    code: str
    name: str
    n: int
    mean_y: float
