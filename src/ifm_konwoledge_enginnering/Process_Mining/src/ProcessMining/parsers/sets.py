import re
from pathlib import Path

from ProcessMining.parsers.errors import DataError

SETS_DIR = Path(__file__).resolve().parents[3] / "data" / "zestawy"
SET_FILES = ["opis.json", "sprawy.csv", "zdarzenia.csv"]


def available_sets() -> list[str]:
    return sorted(path.name for path in SETS_DIR.iterdir() if path.is_dir())


def resolve_set_dir(source: int | str | Path) -> Path:
    if isinstance(source, Path):
        directory = source
    else:
        directory = SETS_DIR / _set_name(source)
        if not directory.is_dir():
            raise ValueError(f"unknown set {source!r}; available: {', '.join(available_sets())}")

    missing = [name for name in SET_FILES if not (directory / name).is_file()]
    if missing:
        raise DataError([f"{directory}: missing {', '.join(missing)}"])
    return directory


def _set_name(source: int | str) -> str:
    if isinstance(source, int):
        return f"k{source:02d}"
    match = re.fullmatch(r"k(\d+)", source)
    if not match:
        raise ValueError(f"invalid set {source!r}; use a number or a name like 'k39'")
    return f"k{int(match[1]):02d}"
