import numpy as np
import pytest

from Radon.algorithms.guards import require_train_data
from Radon.algorithms.transforms import build_model_data
from Radon.models.county import County
from Radon.models.dataset import Dataset
from Radon.models.description import Description, StateInfo
from Radon.models.house import DataPurpose, House, HouseData


def make_dataset():
    desc = Description(StateInfo("MN", "Minnesota", "27"), "pCi/L", 0.1, 4.0, ("piwnica", "parter"))
    counties = [County("27001", "A", -93.0, 46.0, 10.0, 1.0),
                County("27003", "B", -93.0, 45.0, 10.0, float(np.e)),
                County("27005", "C", -94.0, 45.0, 10.0, 2.0)]
    train = HouseData(DataPurpose.Train, [House(1, "27003", 0, 0.0), House(2, "27001", 1, 4.0)])
    test = HouseData(DataPurpose.Test, [House(3, "27005", 0, 2.0)])
    return Dataset(desc, counties, train, test, [], {})


def test_y_is_log_with_floor_at_min_value():
    md = build_model_data(make_dataset(), make_dataset().train)
    assert abs(md.y[0] - np.log(0.1)) < 1e-12  # R = 0.0 replaced by 0.1
    assert abs(md.y[1] - np.log(4.0)) < 1e-12


def test_indices_floor_and_uranium_cover_all_counties():
    ds = make_dataset()
    md = build_model_data(ds, ds.train)
    assert list(md.county_idx) == [1, 0] and list(md.floor) == [0, 1]
    assert len(md.county_codes) == 3 and len(md.u) == 3  # county 27005 has no training data
    assert abs(md.u[1] - 1.0) < 1e-12 and md.u[0] == 0.0


def test_training_code_rejects_test_data():
    ds = make_dataset()
    require_train_data(ds.train)
    with pytest.raises(ValueError, match="Test"):
        require_train_data(ds.test)
