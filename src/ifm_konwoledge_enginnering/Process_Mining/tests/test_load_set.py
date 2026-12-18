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


def test_unknown_set_is_rejected():
    with pytest.raises(ValueError, match="unknown set 'k99'"):
        load_set("k99")
