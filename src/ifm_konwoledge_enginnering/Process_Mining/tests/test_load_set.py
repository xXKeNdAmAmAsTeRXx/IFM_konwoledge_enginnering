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
    commune, cases, events = load_set(make_set())

    assert commune.name == "Test gmina"
    assert len(cases) == 1
    assert len(events) == 2


def test_collects_errors_from_all_files(make_set):
    directory = make_set(sprawy=SPRAWY_BAD_DEPARTMENT, zdarzenia=ZDARZENIA_BAD_ACTIVITY)

    with pytest.raises(DataError) as error:
        load_set(directory)

    assert len(error.value.errors) == 2
    assert any("unknown department 'Nowe'" in e for e in error.value.errors)
    assert any("unknown activity 'Nope'" in e for e in error.value.errors)


def test_sample_data_reports_test_accounts(sample_dir):
    with pytest.warns(UserWarning, match="duplicate event dropped"):
        with pytest.raises(DataError) as error:
            load_set(sample_dir)

    errors = error.value.errors
    assert any("invalid resource 'TEST'" in e for e in errors)
    assert all("invalid resource" in e or "not in sprawy" in e for e in errors)
