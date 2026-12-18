import pandas as pd
import pytest

from ProcessMining.parsers import load_set

SPRAWY = (
    "CaseID,Deadline,Department,Responsible,Channel\n"
    "S1,2022-03-01 10:00:00,General,U1,Desk\n"
    "S2,2022-03-01 10:00:00,General,U2,Post\n"
    "S3,2022-03-01 10:00:00,General,U1,Desk\n"
)
# S1: CR -> T02 after 1 hour (completed)
# S2: CR -> T02 after 2 days (completed)
# S3: a single CR by the system account admin1 (incomplete, zero duration)
ZDARZENIA = (
    "Resource,CaseID,EventID,Activity,Timestamp,Group\n"
    "U1,S1,1,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
    "U1,S1,2,T02 Check confirmation of receipt,2022-01-10 10:00:00,EMPTY\n"
    "U2,S2,3,Confirmation of receipt,2022-02-01 10:00:00,Group 1\n"
    "U2,S2,4,T02 Check confirmation of receipt,2022-02-03 10:00:00,Group 2\n"
    "admin1,S3,5,Confirmation of receipt,2022-02-05 08:00:00,Group 1\n"
)


@pytest.fixture
def stats(make_set):
    _, _, _, stats = load_set(make_set(sprawy=SPRAWY, zdarzenia=ZDARZENIA))
    return stats


def test_counts(stats):
    assert stats["n_cases"] == 3
    assert stats["n_events"] == 5
    assert stats["n_activities"] == 2
    assert stats["n_employees"] == 2


def test_no_duplicate_events_in_clean_set(stats):
    assert stats["n_duplicate_events"] == 0


def test_data_quality_is_clean_for_regular_accounts(stats):
    quality = stats["data_quality"]
    assert dict(zip(quality["check"], quality["count"])) == {
        "duplicate_events": 0,
        "test_account_events": 0,
        "test_account_cases": 0,
        "incomplete_cases": 1,
        "same_timestamp_events": 0,
        "system_account_events": 1,
    }


def test_data_quality_counts_test_accounts(make_set):
    sprawy = (
        "CaseID,Deadline,Department,Responsible,Channel\n"
        "S1,2022-03-01 10:00:00,General,U1,Desk\n"
        "S2,2022-03-01 10:00:00,General,test,Post\n"
    )
    zdarzenia = (
        "Resource,CaseID,EventID,Activity,Timestamp,Group\n"
        "U1,S1,1,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
        "test,S2,2,Confirmation of receipt,2022-01-11 09:00:00,Group 1\n"
        "TEST,S2,3,T02 Check confirmation of receipt,2022-01-11 10:00:00,EMPTY\n"
    )

    _, _, _, stats = load_set(make_set(sprawy=sprawy, zdarzenia=zdarzenia))

    quality = stats["data_quality"]
    assert dict(zip(quality["check"], quality["count"])) == {
        "duplicate_events": 0,
        "test_account_events": 2,
        "test_account_cases": 1,
        "incomplete_cases": 1,
        "same_timestamp_events": 0,
        "system_account_events": 0,
    }


def test_counts_dropped_duplicate_events(make_set):
    duplicate = "U1,S1,6,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"

    with pytest.warns(UserWarning, match="duplicate event dropped"):
        _, _, _, stats = load_set(make_set(sprawy=SPRAWY, zdarzenia=ZDARZENIA + duplicate))

    assert stats["n_duplicate_events"] == 1
    assert stats["n_events"] == 5


def test_period(stats):
    start, end = stats["period"]
    assert start.tz_localize(None) == pd.Timestamp("2022-01-10 09:00:00")
    assert end.tz_localize(None) == pd.Timestamp("2022-02-05 08:00:00")


def test_events_per_case(stats):
    frame = stats["events_per_case"]
    assert dict(zip(frame["events"], frame["cases"])) == {1: 1, 2: 2}


def test_variants(stats):
    assert stats["n_variants"] == 2
    top = stats["top_variants"]
    assert top["variant"].tolist() == ["CR > T02", "CR"]
    assert top["cases"].tolist() == [2, 1]
    assert top["cumulative_share"].tolist() == pytest.approx([2 / 3, 1.0])


def test_completed_and_incomplete_cases(stats):
    assert stats["n_completed_cases"] == 2
    assert stats["n_incomplete_cases"] == 1


def test_duration_histogram_excludes_zero_duration_cases(stats):
    histogram = stats["duration_histogram"]
    assert histogram["unit"] == "days"
    assert histogram["excluded_zero_duration"] == 1
    assert sum(histogram["counts"]) == 2
    assert len(histogram["edges"]) == len(histogram["counts"]) + 1
    assert histogram["edges"][0] == pytest.approx(1 / 24)
    assert histogram["edges"][-1] == pytest.approx(2)


def test_new_cases_per_month(stats):
    frame = stats["new_cases_per_month"]
    assert dict(zip(frame["month"], frame["cases"])) == {"2022-01": 1, "2022-02": 2}


def test_channels_and_departments(stats):
    channels = stats["channels"]
    departments = stats["departments"]
    assert dict(zip(channels["channel"], channels["cases"])) == {"Desk": 2, "Post": 1}
    assert dict(zip(departments["department"], departments["cases"])) == {"General": 3}
    assert channels["share"].tolist() == pytest.approx([2 / 3, 1 / 3])
