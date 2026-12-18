import warnings
from collections import Counter
from pathlib import Path

import pandas as pd
import pm4py
from pm4py.objects.log.obj import Event as PmEvent
from pm4py.objects.log.obj import EventLog, Trace

from ProcessMining.models.Commune import Commune
from ProcessMining.models.Event import Event
from ProcessMining.parsers.common import is_test_account

MODEL_FILE = "model_normatywny.pnml"
IMPACT_COLUMNS = ["step", "cases", "variants", "fit_share", "fit_complete_share"]


def event_key(event: Event) -> tuple:
    return (event.caseId, event.activityCode, event.timeStamp, event.resource, event.group)


def unique_events(events: list[Event]) -> list[Event]:
    seen = set()
    kept = []
    for event in events:
        key = event_key(event)
        if key not in seen:
            seen.add(key)
            kept.append(event)
    return kept


def drop_duplicate_events(events: list[Event]) -> list[Event]:
    kept = unique_events(events)
    dropped = len(events) - len(kept)
    if dropped:
        warnings.warn(f"duplicate event dropped: {dropped} event(s)")
    return kept


def find_test_case_ids(events: list[Event]) -> set[int]:
    all_test: dict[int, bool] = {}
    for event in events:
        all_test[event.caseId] = all_test.get(event.caseId, True) and is_test_account(event.resource)
    return {case_id for case_id, only_test in all_test.items() if only_test}


def drop_test_records(cases: dict, events: list[Event]) -> tuple[dict, list[Event]]:
    test_ids = find_test_case_ids(events)
    kept_cases = {case_id: case for case_id, case in cases.items() if case_id not in test_ids}
    kept_events = [
        event
        for event in events
        if event.caseId not in test_ids and not is_test_account(event.resource)
    ]
    return kept_cases, kept_events


def drop_incomplete_cases(
    cases: dict, events: list[Event], commune: Commune
) -> tuple[dict, list[Event]]:
    completed = {
        case_id
        for case_id, trace in _traces(events).items()
        if trace[-1].activityCode in commune.endActivitiesCodes
    }
    kept_cases = {case_id: case for case_id, case in cases.items() if case_id in completed}
    kept_events = [event for event in events if event.caseId in completed]
    return kept_cases, kept_events


def compute_quality_tables(
    events: list[Event], commune: Commune, n_duplicate_events: int, model_path: Path
) -> dict[str, pd.DataFrame]:
    return {
        "data_quality": compute_data_quality(events, commune, n_duplicate_events),
        "data_quality_impact": compute_impact(events, commune, model_path),
        "incomplete_last_activities": incomplete_cases_table(unique_events(events), commune),
        "system_account_activities": system_accounts_table(unique_events(events), commune),
    }


def compute_data_quality(
    events: list[Event], commune: Commune, n_duplicate_events: int
) -> pd.DataFrame:
    unique = unique_events(events)
    system_accounts = commune.systemAccounts
    timestamps = Counter((event.caseId, event.timeStamp) for event in unique)
    same_timestamp = sum(count for count in timestamps.values() if count > 1)
    incomplete = sum(
        1
        for trace in _traces(unique).values()
        if trace[-1].activityCode not in commune.endActivitiesCodes
    )
    return pd.DataFrame(
        {
            "check": [
                "duplicate_events",
                "test_account_events",
                "test_account_cases",
                "incomplete_cases",
                "same_timestamp_events",
                "system_account_events",
            ],
            "count": [
                n_duplicate_events,
                sum(is_test_account(event.resource) for event in events),
                len(find_test_case_ids(events)),
                incomplete,
                same_timestamp,
                sum(event.resource in system_accounts for event in events),
            ],
        }
    )


def incomplete_cases_table(events: list[Event], commune: Commune) -> pd.DataFrame:
    counts = Counter(
        commune.activities.code_to_name(trace[-1].activityCode)
        for trace in _traces(events).values()
        if trace[-1].activityCode not in commune.endActivitiesCodes
    )
    return pd.DataFrame(counts.most_common(), columns=["last_activity", "cases"])


def system_accounts_table(events: list[Event], commune: Commune) -> pd.DataFrame:
    counts = Counter(
        (event.resource, commune.activities.code_to_name(event.activityCode))
        for event in events
        if event.resource in commune.systemAccounts
    )
    rows = [(account, activity, count) for (account, activity), count in counts.most_common()]
    return pd.DataFrame(rows, columns=["account", "activity", "events"])


def compute_impact(events: list[Event], commune: Commune, model_path: Path) -> pd.DataFrame:
    if not model_path.is_file():
        return pd.DataFrame(columns=IMPACT_COLUMNS)

    net, initial, final = pm4py.read_pnml(str(model_path))
    unique = unique_events(events)
    test_ids = find_test_case_ids(events)
    system_accounts = set(commune.systemAccounts)
    without_tests = [event for event in unique if event.caseId not in test_ids]
    steps = [
        ("surowe dane", events),
        ("bez duplikatów", unique),
        ("bez spraw testowych", without_tests),
        (
            "bez kont systemowych (scenariusz)",
            [event for event in without_tests if event.resource not in system_accounts],
        ),
    ]
    rows = []
    for name, step_events in steps:
        fit_all, fit_complete, variants, cases = _replay(step_events, commune, net, initial, final)
        rows.append((name, cases, variants, fit_all, fit_complete))
    return pd.DataFrame(rows, columns=IMPACT_COLUMNS)


def _replay(events, commune, net, initial, final) -> tuple[float, float, int, int]:
    traces = _traces(events)
    names = {
        case_id: [commune.activities.code_to_name(event.activityCode) for event in trace]
        for case_id, trace in traces.items()
    }
    log = EventLog()
    for case_id in traces:
        trace = Trace()
        for name in names[case_id]:
            trace.append(PmEvent({"concept:name": name}))
        log.append(trace)

    diagnostics = pm4py.conformance_diagnostics_token_based_replay(log, net, initial, final)
    fit = [bool(item["trace_is_fit"]) for item in diagnostics]
    complete = [
        traces[case_id][-1].activityCode in commune.endActivitiesCodes for case_id in traces
    ]
    fit_complete = [flag for flag, done in zip(fit, complete) if done]

    variants = len({tuple(sequence) for sequence in names.values()})
    fit_all_share = sum(fit) / len(fit) if fit else float("nan")
    fit_complete_share = sum(fit_complete) / len(fit_complete) if fit_complete else float("nan")
    return fit_all_share, fit_complete_share, variants, len(traces)


def _traces(events: list[Event]) -> dict[int, list[Event]]:
    traces: dict[int, list[Event]] = {}
    for event in sorted(events, key=lambda item: (item.timeStamp, item.eventId)):
        traces.setdefault(event.caseId, []).append(event)
    return traces
