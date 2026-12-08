from pathlib import Path
from typing import NoReturn


class DataFormatError(ValueError):
    """Invalid input file. The message says where the problem is."""


def fail(
    path: Path | str,
    message: str,
    *,
    line: int | None = None,
    column: int | str | None = None,
    json_path: str | None = None,
) -> NoReturn:
    """Raise DataFormatError with a location prefix: file, line, column or JSON path."""
    parts = [str(path)]
    if line is not None:
        parts.append(f"linia {line}")
    if column is not None:
        parts.append(f"kolumna {column}")
    if json_path is not None:
        parts.append(f"ścieżka {json_path}")
    raise DataFormatError(f"{', '.join(parts)}: {message}")
