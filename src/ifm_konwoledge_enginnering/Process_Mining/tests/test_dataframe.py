import pandas as pd

from ProcessMining.parsers import load_set, to_dataframe


def test_builds_pm4py_dataframe(make_set):
    commune, cases, events = load_set(make_set())

    df = to_dataframe(cases, events)

    assert df["concept:name"].tolist() == ["CR", "T02"]
    assert df["case:concept:name"].nunique() == 1
    assert df["org:resource"].tolist() == ["U1", "U1"]
    assert df["case:channel"].tolist() == ["Desk", "Desk"]
    assert df["case:department"].tolist() == ["General", "General"]
    assert df["case:responsible"].tolist() == ["U1", "U1"]
    assert df["org:group"].iloc[0] == "Group 1"
    assert pd.isna(df["org:group"].iloc[1])
    assert "case:deadline" in df.columns
    assert df["time:timestamp"].is_monotonic_increasing
