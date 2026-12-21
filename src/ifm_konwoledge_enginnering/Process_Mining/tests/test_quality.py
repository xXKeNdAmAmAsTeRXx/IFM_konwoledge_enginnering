import pytest

from ProcessMining.parsers import load_set

HEADER = "Resource,CaseID,EventID,Activity,Timestamp,Group\n"
SPRAWY = (
    "CaseID,Deadline,Department,Responsible,Channel\n"
    "S1,2022-01-01 10:00:00,General,U1,Desk\n"
    "S2,2022-01-01 10:00:00,General,U2,Post\n"
)


def checks(stats):
    quality = stats["data_quality"]
    return dict(zip(quality["check"], quality["count"]))


def test_events_differing_only_by_group_are_not_duplicates(make_set):
    zdarzenia = (
        HEADER
        + "U1,S1,1,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
        + "U1,S1,2,Confirmation of receipt,2022-01-10 09:00:00,Group 2\n"
    )

    _, _, _, stats = load_set(make_set(sprawy=SPRAWY, zdarzenia=zdarzenia))

    assert stats["n_duplicate_events"] == 0
    assert stats["n_events"] == 2


def test_same_timestamp_events_are_counted(make_set):
    zdarzenia = (
        HEADER
        + "U1,S1,1,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
        + "U1,S1,2,T02 Check confirmation of receipt,2022-01-10 09:00:00,EMPTY\n"
        + "U2,S2,3,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
    )

    _, _, _, stats = load_set(make_set(sprawy=SPRAWY, zdarzenia=zdarzenia))

    assert checks(stats)["same_timestamp_events"] == 2


def test_incomplete_cases_are_grouped_by_last_activity(make_set):
    zdarzenia = (
        HEADER
        + "U1,S1,1,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
        + "U1,S1,2,T02 Check confirmation of receipt,2022-01-10 10:00:00,EMPTY\n"
        + "U2,S2,3,Confirmation of receipt,2022-01-11 09:00:00,Group 1\n"
    )

    _, _, _, stats = load_set(make_set(sprawy=SPRAWY, zdarzenia=zdarzenia))

    assert checks(stats)["incomplete_cases"] == 1
    table = stats["incomplete_last_activities"]
    assert table.to_dict("records") == [{"last_activity": "Confirmation of receipt", "cases": 1}]


def test_system_account_activities_are_listed(make_set):
    zdarzenia = (
        HEADER
        + "U1,S1,1,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
        + "admin1,S1,2,T02 Check confirmation of receipt,2022-01-10 10:00:00,EMPTY\n"
    )

    _, _, _, stats = load_set(make_set(sprawy=SPRAWY, zdarzenia=zdarzenia))

    assert checks(stats)["system_account_events"] == 1
    table = stats["system_account_activities"]
    assert table.to_dict("records") == [
        {"account": "admin1", "activity": "T02 Check confirmation of receipt", "events": 1}
    ]


def test_case_with_test_responsible_but_other_events_is_kept(make_set):
    sprawy = (
        "CaseID,Deadline,Department,Responsible,Channel\n"
        "S1,2022-01-01 10:00:00,General,test,Desk\n"
    )
    zdarzenia = (
        HEADER
        + "U1,S1,1,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
        + "U1,S1,2,T02 Check confirmation of receipt,2022-01-10 10:00:00,EMPTY\n"
    )

    _, _, _, stats = load_set(make_set(sprawy=sprawy, zdarzenia=zdarzenia), load_test_records=False)

    assert stats["n_cases"] == 1
    assert checks(stats)["test_account_cases"] == 0


def test_impact_table_has_one_row_per_step(sample_dir):
    _, _, _, stats = load_set(sample_dir)

    impact = stats["data_quality_impact"]
    assert impact["step"].tolist() == [
        "surowe dane",
        "bez duplikatów",
        "bez spraw testowych",
        "bez kont systemowych (scenariusz)",
    ]
    assert impact["fit_share"].between(0, 1).all()
    assert impact["cases"].is_monotonic_decreasing


def test_impact_table_is_empty_without_model(make_set):
    _, _, _, stats = load_set(make_set())

    assert stats["data_quality_impact"].empty
