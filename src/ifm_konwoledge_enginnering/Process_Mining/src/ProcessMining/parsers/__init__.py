from pathlib import Path

from ProcessMining.parsers.cases import parse_cases
from ProcessMining.parsers.commune import parse_commune
from ProcessMining.parsers.dataframe import to_dataframe, to_event_log, write_xes
from ProcessMining.parsers.errors import DataError
from ProcessMining.parsers.events import parse_events
from ProcessMining.parsers.sets import resolve_set_dir
from ProcessMining.parsers.statistics import compute_statistics


def load_set(source, save_to: Path | None = None):
    directory = resolve_set_dir(source)
    commune = parse_commune(directory / "opis.json")
    errors: list[str] = []
    duplicates: list[str] = []
    cases = parse_cases(directory / "sprawy.csv", commune, errors)
    events = parse_events(directory / "zdarzenia.csv", commune, cases, errors, duplicates)
    if errors:
        raise DataError(errors)

    log_df = to_dataframe(list(cases.values()), events)
    log = to_event_log(log_df)
    if save_to is not None:
        write_xes(log, save_to)
    stats = compute_statistics(log_df, commune, len(duplicates))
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
