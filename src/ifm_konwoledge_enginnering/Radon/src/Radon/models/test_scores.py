from dataclasses import dataclass


@dataclass(frozen=True)
class TestScores:
    """Predictive scores of y on test.csv, separately for known and new counties."""

    __test__ = False  # not a pytest test class

    lpd_known: float  # mean log predictive density
    lpd_new: float
    rmse_known: float  # RMSE of the predictive mean of y
    rmse_new: float
    n_known: int
    n_new: int
