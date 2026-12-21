from datetime import datetime

import pytest

from ProcessMining.parsers import DataError, parse_cases, parse_commune

HEADER = "CaseID,Deadline,Department,Responsible,Channel\n"
VALID_ROW = "S1,2022-01-01 10:00:00,General,U1,Desk\n"


def run_cases(directory):
    commune = parse_commune(directory / "opis.json")
    errors = []
    cases = parse_cases(directory / "sprawy.csv", commune, errors)
    return cases, errors


def test_parses_valid_case(make_set):
    cases, errors = run_cases(make_set())

    assert errors == []
    case = cases[1]
    assert case.caseId == 1
    assert case.channel == "Desk"
    assert case.department == "General"
    assert case.responsible == "U1"
    assert case.deadline == datetime(2022, 1, 1, 10, 0, 0)


@pytest.mark.parametrize("responsible", ["admin1", "TEST", "test"])
def test_accepts_admin_and_test_accounts_as_responsible(make_set, responsible):
    cases, errors = run_cases(make_set(sprawy=HEADER + f"S1,2022-01-01 10:00:00,General,{responsible},Desk\n"))

    assert errors == []
    assert cases[1].responsible == responsible


@pytest.mark.parametrize(
    "row, message",
    [
        ("S2,2022-01-01 10:00:00,Nowe,U1,Desk", "unknown department 'Nowe'"),
        ("S2,2022-01-01 10:00:00,General,U1,Fax", "unknown channel 'Fax'"),
        ("S2,2022-01-01 10:00:00,General,bob,Desk", "invalid resource 'bob'"),
        ("S2,01-01-2022,General,U1,Desk", "invalid timestamp '01-01-2022'"),
        ("X2,2022-01-01 10:00:00,General,U1,Desk", "invalid CaseID 'X2'"),
        ("S2,,General,U1,Desk", "missing Deadline"),
    ],
)
def test_invalid_row_is_reported_and_skipped(make_set, row, message):
    cases, errors = run_cases(make_set(sprawy=HEADER + VALID_ROW + row + "\n"))

    assert list(cases) == [1]
    assert len(errors) == 1
    assert message in errors[0]


def test_duplicate_case_id(make_set):
    cases, errors = run_cases(make_set(sprawy=HEADER + VALID_ROW + VALID_ROW))

    assert list(cases) == [1]
    assert len(errors) == 1
    assert "duplicate CaseID 'S1'" in errors[0]


def test_missing_column_raises(make_set):
    directory = make_set(sprawy="CaseID,Deadline,Department,Responsible\nS1,2022-01-01 10:00:00,General,U1\n")

    with pytest.raises(DataError, match="missing column"):
        run_cases(directory)
