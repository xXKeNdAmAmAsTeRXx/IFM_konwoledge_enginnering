import pandas as pd

from ProcessMining.models.Case import Case
from ProcessMining.models.Commune import Commune
from ProcessMining.models.Event import Event
from ProcessMining.parsers.common import is_test_account


def compute_data_quality(
    cases: dict[int, Case], events: list[Event], commune: Commune, n_duplicate_events: int
) -> pd.DataFrame:
    system_accounts = commune.systemAccounts
    test_events = sum(is_test_account(event.resource, system_accounts) for event in events)
    test_cases = sum(is_test_account(case.responsible, system_accounts) for case in cases.values())
    return pd.DataFrame(
        {
            "check": ["duplicate_events", "test_account_events", "test_account_cases"],
            "count": [n_duplicate_events, test_events, test_cases],
        }
    )


def drop_test_records(
    cases: dict[int, Case], events: list[Event], commune: Commune
) -> tuple[dict[int, Case], list[Event]]:
    system_accounts = commune.systemAccounts
    test_case_ids = {
        case_id
        for case_id, case in cases.items()
        if is_test_account(case.responsible, system_accounts)
    }
    kept_cases = {case_id: case for case_id, case in cases.items() if case_id not in test_case_ids}
    kept_events = [
        event
        for event in events
        if event.caseId not in test_case_ids
        and not is_test_account(event.resource, system_accounts)
    ]
    return kept_cases, kept_events
