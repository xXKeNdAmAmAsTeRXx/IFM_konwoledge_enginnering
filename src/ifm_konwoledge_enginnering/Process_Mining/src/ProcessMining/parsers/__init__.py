from pathlib import Path

from ProcessMining.parsers.cases import parse_cases
from ProcessMining.parsers.commune import parse_commune
from ProcessMining.parsers.dataframe import to_dataframe, to_event_log, write_xes
from ProcessMining.parsers.errors import DataError
from ProcessMining.parsers.events import parse_events
from ProcessMining.parsers.quality import (
    MODEL_FILE,
    compute_quality_tables,
    drop_duplicate_events,
    drop_incomplete_cases,
    drop_test_records,
)
from ProcessMining.parsers.sets import resolve_set_dir
from ProcessMining.parsers.statistics import compute_statistics


def load_set(
    source,
    save_to: Path | None = None,
    *,
    load_duplicated: bool = False,
    load_test_records: bool = True,
    load_completed_only: bool = False,
):
    directory = resolve_set_dir(source)
    commune = parse_commune(directory / "opis.json")
    errors: list[str] = []
    duplicates: list[str] = []
    cases = parse_cases(directory / "sprawy.csv", commune, errors)
    events = parse_events(
        directory / "zdarzenia.csv",
        commune,
        cases,
        errors,
        duplicates,
        keep_duplicates=True,
    )
    if errors:
        raise DataError(errors)

    quality = compute_quality_tables(events, commune, len(duplicates), directory / MODEL_FILE)
    loaded_events = events if load_duplicated else drop_duplicate_events(events)
    loaded_cases = cases
    if not load_test_records:
        loaded_cases, loaded_events = drop_test_records(cases, loaded_events)
    if load_completed_only:
        loaded_cases, loaded_events = drop_incomplete_cases(loaded_cases, loaded_events, commune)

    log_df = to_dataframe(list(loaded_cases.values()), loaded_events)
    log = to_event_log(log_df)
    if save_to is not None:
        write_xes(log, save_to)
    stats = compute_statistics(log_df, commune, len(duplicates))
    stats.update(quality)
    return commune, log_df, log, stats


__all__ = [
    "DataError",
    "compute_statistics",
    "load_set",
    "parse_cases",
    "parse_commune",
    "parse_events",
    "resolve_set_dir",
    "to_dataframe",
    "to_event_log",
    "write_xes",
]
