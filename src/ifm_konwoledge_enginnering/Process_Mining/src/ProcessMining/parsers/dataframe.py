from pathlib import Path

import pandas as pd
import pm4py

from ProcessMining.models.Case import Case
from ProcessMining.models.Event import Event


def to_dataframe(cases: list[Case], events: list[Event]) -> pd.DataFrame:
    case_by_id = {case.caseId: case for case in cases}
    rows = []
    for event in sorted(events, key=lambda item: (item.caseId, item.timeStamp, item.eventId)):
        case = case_by_id[event.caseId]
        rows.append(
            {
                "case:concept:name": event.caseId,
                "concept:name": event.activityCode,
                "time:timestamp": event.timeStamp,
                "org:resource": event.resource,
                "org:group": event.group,
                "eventId": event.eventId,
                "case:channel": case.channel,
                "case:department": case.department,
                "case:responsible": case.responsible,
                "case:deadline": case.deadline,
            }
        )
    return pm4py.format_dataframe(
        pd.DataFrame(rows),
        case_id="case:concept:name",
        activity_key="concept:name",
        timestamp_key="time:timestamp",
    )


def to_event_log(log_df: pd.DataFrame):
    return pm4py.convert_to_event_log(log_df)


def write_xes(log, path: Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pm4py.write_xes(log, str(path), variant_str="line_by_line")
