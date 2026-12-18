from pathlib import Path

from ProcessMining.models.Case import Case
from ProcessMining.models.Commune import Commune
from ProcessMining.parsers.common import (
    check_known,
    is_valid_resource,
    parse_case_id,
    parse_timestamp,
    read_rows,
    require,
)

COLUMNS = ["CaseID", "Deadline", "Department", "Responsible", "Channel"]


def parse_cases(path: Path, commune: Commune, errors: list[str]) -> dict[int, Case]:
    cases = {}
    for line, row in read_rows(path, COLUMNS):
        try:
            values = require(row, COLUMNS)
            case_id = parse_case_id(values["CaseID"])
            if case_id in cases:
                raise ValueError(f"duplicate CaseID {values['CaseID']!r}")
            check_known(values["Department"], commune.departments, "department")
            check_known(values["Channel"], commune.channels, "channel")
            if not is_valid_resource(values["Responsible"], commune.systemAccounts):
                raise ValueError(f"invalid resource {values['Responsible']!r}")
            cases[case_id] = Case(
                caseId=case_id,
                channel=values["Channel"],
                department=values["Department"],
                responsible=values["Responsible"],
                deadline=parse_timestamp(values["Deadline"]),
            )
        except ValueError as error:
            errors.append(f"{path}:{line}: {error}")
    return cases
