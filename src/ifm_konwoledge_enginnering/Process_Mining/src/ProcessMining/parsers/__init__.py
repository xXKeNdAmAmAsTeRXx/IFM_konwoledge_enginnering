from pathlib import Path

from ProcessMining.parsers.cases import parse_cases
from ProcessMining.parsers.commune import parse_commune
from ProcessMining.parsers.dataframe import to_dataframe
from ProcessMining.parsers.errors import DataError
from ProcessMining.parsers.events import parse_events


def load_set(directory: Path):
    directory = Path(directory)
    commune = parse_commune(directory / "opis.json")
    errors: list[str] = []
    cases = parse_cases(directory / "sprawy.csv", commune, errors)
    events = parse_events(directory / "zdarzenia.csv", commune, cases, errors)
    if errors:
        raise DataError(errors)
    return commune, list(cases.values()), events


__all__ = ["DataError", "load_set", "parse_cases", "parse_commune", "parse_events", "to_dataframe"]
