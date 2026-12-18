from datetime import datetime

import pytest

from ProcessMining.parsers import parse_cases, parse_commune, parse_events

HEADER = "Resource,CaseID,EventID,Activity,Timestamp,Group\n"
VALID_ROW = "U1,S1,10,Confirmation of receipt,2022-01-02 10:00:00,Group 1\n"
SPRAWY = "CaseID,Deadline,Department,Responsible,Channel\nS1,2022-01-01 10:00:00,General,U1,Desk\n"


def run_events(directory):
    commune = parse_commune(directory / "opis.json")
    errors = []
    cases = parse_cases(directory / "sprawy.csv", commune, errors)
    events = parse_events(directory / "zdarzenia.csv", commune, cases, errors)
    return events, errors


def test_parses_valid_events(make_set):
    events, errors = run_events(make_set())

    assert errors == []
    assert len(events) == 2
    first, second = events
    assert first.eventId == 10
    assert first.caseId == 1
    assert first.activityCode == "CR"
    assert first.timeStamp == datetime(2022, 1, 2, 10, 0, 0)
    assert first.resource == "U1"
    assert first.group == "Group 1"
    assert second.activityCode == "T02"
    assert second.group is None


def test_accepts_admin_as_resource(make_set):
    events, errors = run_events(make_set(zdarzenia=HEADER + "admin1,S1,10,Confirmation of receipt,2022-01-02 10:00:00,Group 1\n"))

    assert errors == []
    assert events[0].resource == "admin1"


@pytest.mark.parametrize(
    "row, message",
    [
        ("U1,S1,10,Nope,2022-01-02 10:00:00,Group 1", "unknown activity 'Nope'"),
        ("TEST,S1,10,Confirmation of receipt,2022-01-02 10:00:00,Group 1", "invalid resource 'TEST'"),
        ("U1,S9,10,Confirmation of receipt,2022-01-02 10:00:00,Group 1", "CaseID 'S9' not in sprawy"),
        ("U1,S1,10,Confirmation of receipt,02.01.2022,Group 1", "invalid timestamp '02.01.2022'"),
        ("U1,S1,abc,Confirmation of receipt,2022-01-02 10:00:00,Group 1", "invalid EventID 'abc'"),
        ("U1,S1,10,Confirmation of receipt,2022-01-02 10:00:00,", "missing Group"),
    ],
)
def test_invalid_row_is_reported_and_skipped(make_set, row, message):
    events, errors = run_events(make_set(sprawy=SPRAWY, zdarzenia=HEADER + VALID_ROW + row + "\n"))

    assert len(events) == 1
    assert len(errors) == 1
    assert message in errors[0]


def test_duplicate_event_is_dropped_with_warning(make_set):
    directory = make_set(zdarzenia=HEADER + VALID_ROW + VALID_ROW.replace(",10,", ",99,"))

    with pytest.warns(UserWarning, match="duplicate event dropped"):
        events, errors = run_events(directory)

    assert errors == []
    assert len(events) == 1
