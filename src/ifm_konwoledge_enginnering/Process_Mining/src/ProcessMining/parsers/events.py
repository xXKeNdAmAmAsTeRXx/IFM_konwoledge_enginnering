import warnings
from pathlib import Path

from ProcessMining.models.Case import Case
from ProcessMining.models.Commune import Commune
from ProcessMining.models.Event import Event
from ProcessMining.parsers.common import (
    NOT_A_GROUP,
    is_valid_resource,
    parse_case_id,
    parse_timestamp,
    read_rows,
    require,
)

COLUMNS = ["Resource", "CaseID", "EventID", "Activity", "Timestamp", "Group"]


def parse_events(
    path: Path,
    commune: Commune,
    cases: dict[int, Case],
    errors: list[str],
    duplicates: list[str] | None = None,
    keep_duplicates: bool = False,
) -> list[Event]:
    events = []
    seen = set()
    for line, row in read_rows(path, COLUMNS):
        try:
            values = require(row, COLUMNS)
            if not is_valid_resource(values["Resource"], commune.systemAccounts):
                raise ValueError(f"invalid resource {values['Resource']!r}")
            case_id = parse_case_id(values["CaseID"])
            if case_id not in cases:
                raise ValueError(f"CaseID {values['CaseID']!r} not in sprawy")
            activity_code = commune.activities.name_to_code(values["Activity"])
            if activity_code is None:
                raise ValueError(f"unknown activity {values['Activity']!r}")
            if not values["EventID"].isdigit():
                raise ValueError(f"invalid EventID {values['EventID']!r}")
            event_id = int(values["EventID"])
            timestamp = parse_timestamp(values["Timestamp"])
        except ValueError as error:
            errors.append(f"{path}:{line}: {error}")
            continue

        group = None if values["Group"] == NOT_A_GROUP else values["Group"]
        key = (case_id, activity_code, timestamp, values["Resource"], group)
        if key in seen:
            if duplicates is not None:
                duplicates.append(f"{path}:{line}: duplicate event")
            if not keep_duplicates:
                warnings.warn(f"{path}:{line}: duplicate event dropped")
                continue
        seen.add(key)

        events.append(
            Event(
                eventId=event_id,
                caseId=case_id,
                activityCode=activity_code,
                timeStamp=timestamp,
                resource=values["Resource"],
                group=group,
            )
        )
    return events
