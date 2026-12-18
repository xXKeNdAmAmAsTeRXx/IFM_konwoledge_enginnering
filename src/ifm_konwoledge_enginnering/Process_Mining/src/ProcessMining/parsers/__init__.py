from pathlib import Path

from ProcessMining.parsers.cases import parse_cases
from ProcessMining.parsers.commune import parse_commune
from ProcessMining.parsers.dataframe import to_dataframe, to_event_log, write_xes
from ProcessMining.parsers.errors import DataError
from ProcessMining.parsers.events import parse_events
from ProcessMining.parsers.quality import compute_data_quality, drop_test_records
from ProcessMining.parsers.sets import resolve_set_dir
from ProcessMining.parsers.statistics import compute_statistics


def load_set(
    source,
    save_to: Path | None = None,
    *,
    load_duplicated: bool = False,
    load_test_records: bool = True,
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
        keep_duplicates=load_duplicated,
    )
    if errors:
        raise DataError(errors)

    data_quality = compute_data_quality(cases, events, commune, len(duplicates))
    if not load_test_records:
        cases, events = drop_test_records(cases, events, commune)

    log_df = to_dataframe(list(cases.values()), events)
    log = to_event_log(log_df)
    if save_to is not None:
        write_xes(log, save_to)
    stats = compute_statistics(log_df, commune, len(duplicates))
    stats["data_quality"] = data_quality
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
