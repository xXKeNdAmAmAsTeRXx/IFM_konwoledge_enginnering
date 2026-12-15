from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from Radon.algorithms.sampler_diagnostics import _column, n_divergences


def test_n_divergences_sums_over_chains():
    flags = np.array([[0, 1, 0], [1, 1, 0]], dtype=bool)
    idata = SimpleNamespace(sample_stats={"diverging": SimpleNamespace(values=flags)})
    assert n_divergences(idata) == 3


def test_column_lookup_tolerates_naming_differences():
    table = pd.DataFrame(columns=["mcse_mean", "ESS bulk", "ess_tail", "R-hat"])
    assert _column(table, "ess_bulk") == "ESS bulk" and _column(table, "ess_tail") == "ess_tail"
    with pytest.raises(KeyError, match="r_hat"):
        _column(table, "r_hat")  # "R-hat" has a hyphen: caller sees a clear error, not a wrong column
