import pandas as pd

from ProcessMining.parsers import load_set


def test_builds_pm4py_dataframe(make_set):
    _, df, _, _ = load_set(make_set())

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


def test_journal_holds_the_logged_events(make_set):
    _, _, log, _ = load_set(make_set())

    assert len(log) == 1
    assert [event["concept:name"] for event in log[0]] == ["CR", "T02"]
