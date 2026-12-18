import pytest

from ProcessMining.parsers import DataError, load_set

SPRAWY_BAD_DEPARTMENT = (
    "CaseID,Deadline,Department,Responsible,Channel\n"
    "S1,2022-01-01 10:00:00,General,U1,Desk\n"
    "S2,2022-01-01 10:00:00,Nowe,U1,Desk\n"
)
ZDARZENIA_BAD_ACTIVITY = (
    "Resource,CaseID,EventID,Activity,Timestamp,Group\n"
    "U1,S1,10,Nope,2022-01-02 10:00:00,Group 1\n"
)


def test_loads_valid_set(make_set):
    commune, log_df, log, stats = load_set(make_set())

    assert commune.name == "Test gmina"
    assert len(log_df) == 2
    assert len(log) == 1
    assert stats["n_cases"] == 1


def test_saves_xes_journal(make_set, tmp_path):
    save_to = tmp_path / "out" / "journal.xes"

    load_set(make_set(), save_to=save_to)

    assert save_to.is_file()


def test_collects_errors_from_all_files(make_set):
    directory = make_set(sprawy=SPRAWY_BAD_DEPARTMENT, zdarzenia=ZDARZENIA_BAD_ACTIVITY)

    with pytest.raises(DataError) as error:
        load_set(directory)

    assert len(error.value.errors) == 2
    assert any("unknown department 'Nowe'" in e for e in error.value.errors)
    assert any("unknown activity 'Nope'" in e for e in error.value.errors)


def test_sample_data_loads_with_test_accounts(sample_dir):
    with pytest.warns(UserWarning, match="duplicate event dropped"):
        _, log_df, _, stats = load_set(sample_dir)

    assert stats["n_cases"] == 1444
    assert stats["n_duplicate_events"] > 0
    assert "TEST" in set(log_df["org:resource"])
    assert "test" in set(log_df["case:responsible"])


FLAG_SPRAWY = (
    "CaseID,Deadline,Department,Responsible,Channel\n"
    "S1,2022-01-01 10:00:00,General,U1,Desk\n"
    "S2,2022-01-01 10:00:00,General,test,Post\n"
)
FLAG_ZDARZENIA = (
    "Resource,CaseID,EventID,Activity,Timestamp,Group\n"
    "U1,S1,1,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
    "U1,S1,2,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
    "test,S2,3,Confirmation of receipt,2022-01-11 09:00:00,Group 1\n"
    "TEST,S1,4,T02 Check confirmation of receipt,2022-01-11 10:00:00,EMPTY\n"
)


def test_duplicates_are_dropped_by_default(make_set):
    with pytest.warns(UserWarning, match="duplicate event dropped"):
        _, log_df, _, stats = load_set(make_set(sprawy=FLAG_SPRAWY, zdarzenia=FLAG_ZDARZENIA))

    assert stats["n_duplicate_events"] == 1
    assert 2 not in set(log_df["eventId"])


def test_load_duplicated_keeps_duplicate_events(make_set):
    _, log_df, _, stats = load_set(
        make_set(sprawy=FLAG_SPRAWY, zdarzenia=FLAG_ZDARZENIA), load_duplicated=True
    )

    assert stats["n_duplicate_events"] == 1
    assert 2 in set(log_df["eventId"])
    assert stats["n_events"] == 4


def test_test_records_are_kept_by_default(make_set):
    with pytest.warns(UserWarning, match="duplicate event dropped"):
        _, log_df, _, stats = load_set(make_set(sprawy=FLAG_SPRAWY, zdarzenia=FLAG_ZDARZENIA))

    assert stats["n_cases"] == 2
    assert "TEST" in set(log_df["org:resource"])


def test_load_test_records_false_drops_test_cases_and_events(make_set):
    with pytest.warns(UserWarning, match="duplicate event dropped"):
        _, log_df, _, stats = load_set(
            make_set(sprawy=FLAG_SPRAWY, zdarzenia=FLAG_ZDARZENIA), load_test_records=False
        )

    assert stats["n_cases"] == 1
    assert set(log_df["case:concept:name"]) == {"1"}
    assert "TEST" not in set(log_df["org:resource"])
    assert "test" not in set(log_df["org:resource"])


def test_data_quality_reports_file_contents_when_test_records_dropped(make_set):
    with pytest.warns(UserWarning, match="duplicate event dropped"):
        _, _, _, stats = load_set(
            make_set(sprawy=FLAG_SPRAWY, zdarzenia=FLAG_ZDARZENIA), load_test_records=False
        )

    quality = dict(zip(stats["data_quality"]["check"], stats["data_quality"]["count"]))
    assert quality["duplicate_events"] == 1
    assert quality["test_account_events"] == 2
    assert quality["test_account_cases"] == 1


def test_completed_only_is_off_by_default(make_set):
    sprawy = (
        "CaseID,Deadline,Department,Responsible,Channel\n"
        "S1,2022-01-01 10:00:00,General,U1,Desk\n"
        "S2,2022-01-01 10:00:00,General,U2,Post\n"
    )
    zdarzenia = (
        "Resource,CaseID,EventID,Activity,Timestamp,Group\n"
        "U1,S1,1,Confirmation of receipt,2022-01-10 09:00:00,Group 1\n"
        "U1,S1,2,T02 Check confirmation of receipt,2022-01-10 10:00:00,EMPTY\n"
        "U2,S2,3,Confirmation of receipt,2022-01-11 09:00:00,Group 1\n"
    )
    directory = make_set(sprawy=sprawy, zdarzenia=zdarzenia)

    _, _, _, default_stats = load_set(directory)
    _, log_df, _, stats = load_set(directory, load_completed_only=True)

    assert default_stats["n_cases"] == 2
    assert stats["n_cases"] == 1
    assert set(log_df["case:concept:name"]) == {"1"}
    assert stats["n_incomplete_cases"] == 0
    assert dict(zip(stats["data_quality"]["check"], stats["data_quality"]["count"]))[
        "incomplete_cases"
    ] == 1


def test_unknown_set_is_rejected():
    with pytest.raises(ValueError, match="unknown set 'k99'"):
        load_set("k99")
