import numpy as np

from Radon.algorithms.summary import county_means, extreme_county_means, summarize, summary_table
from Radon.models.county import County
from Radon.models.dataset import Dataset
from Radon.models.description import Description, StateInfo
from Radon.models.house import DataPurpose, House, HouseData


def toy_dataset():
    """Five counties; E has no data at all, D only test houses. Numbers worked out by hand."""
    desc = Description(StateInfo("MN", "Minnesota", "27"), "pCi/L", 0.1, 4.0, ("piwnica", "parter"))
    counties = [County(f"2700{k}", name, -93.0, 46.0, 10.0, 1.0)
                for k, name in zip((1, 3, 5, 7, 9), "ABCDE")]
    h = lambda i, c, f, r: House(i, f"2700{c}", f, r)
    train = HouseData(DataPurpose.Train, [
        h(1, 1, 0, 4.0),
        h(2, 3, 0, 1.0), h(3, 3, 0, 1.0), h(4, 3, 1, 2.0),
        h(5, 5, 0, 1.0), h(6, 5, 1, 4.0), h(7, 5, 1, 4.0), h(8, 5, 0, 8.0),
    ])
    test = HouseData(DataPurpose.Test, [h(9, 1, 0, 1.0), h(10, 7, 1, 2.0), h(11, 7, 0, 2.0)])
    return Dataset(desc, counties, train, test, [], {})


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


def test_counts_of_houses_and_counties():
    s = summarize(toy_dataset())
    assert (s.n_train, s.n_test, s.n_test_new_counties) == (8, 3, 2)
    assert (s.n_counties, s.n_with_train, s.n_only_test, s.n_without_data) == (5, 3, 1, 1)


def test_distribution_of_houses_per_county():
    c = summarize(toy_dataset()).county_counts  # counties with data have 1, 3, 4 houses
    assert (c.minimum, c.median, c.maximum, c.n_one_house, c.n_at_most_three) == (1, 3.0, 4, 1, 2)


def test_floor_statistics():
    basement, ground = summarize(toy_dataset()).floors
    assert basement.n == 5 and close(basement.share, 5 / 8)
    assert close(basement.geometric_mean, 2.0)  # mean log = (ln4 + 0 + 0 + 0 + ln8) / 5 = ln2
    assert close(basement.share_above_action, 0.4)  # R >= 4: 4.0 and 8.0
    assert ground.n == 3 and close(ground.geometric_mean, 32 ** (1 / 3))
    assert close(ground.share_above_action, 2 / 3)


def test_county_means_only_counties_with_data():
    means = {m.code: m for m in county_means(toy_dataset())}
    assert set(means) == {"27001", "27003", "27005"}
    assert close(means["27001"].mean_y, np.log(4.0)) and means["27003"].n == 3
    assert close(means["27003"].mean_y, np.log(2.0) / 3)


def test_extremes_are_ordered():
    low, high = extreme_county_means(toy_dataset(), k=1)
    assert low[0].name == "B" and high[0].name == "A"


def test_summary_table_has_labelled_rows():
    rows = dict(summary_table(summarize(toy_dataset())))
    assert rows["domy uczące"] == "8" and rows["odsetek pomiarów w piwnicy"] == "62.5%"
