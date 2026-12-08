import csv
from collections.abc import Sequence
from pathlib import Path
from typing import NoReturn

from Radon.parsing.util.errors import fail


class Row:
    """One data row of a CSV file with its line number, for precise error messages."""

    def __init__(self, path: Path, line: int, columns: list[str], values: list[str]):
        self.path = path
        self.line = line
        self.columns = columns
        self._values = dict(zip(columns, values))

    def __getitem__(self, column: str) -> str:
        return self._values[column]

    def fail(self, column: str, message: str) -> NoReturn:
        index = self.columns.index(column) + 1
        fail(self.path, message, line=self.line, column=f"{index} ('{column}')")

    def location(self) -> str:
        return f"{self.path}, linia {self.line}"


def read_table(path: Path | str, expected_columns: Sequence[str]) -> list[Row]:
    """Read a CSV file with a header row.

    Checks: file exists, UTF-8, header has exactly the expected columns (any order),
    every row has as many fields as the header, no empty values. Blank lines are skipped.
    """
    path = Path(path)
    try:
        handle = open(path, encoding="utf-8-sig", newline="")
    except FileNotFoundError:
        fail(path, "brak pliku")
    rows: list[Row] = []
    header: list[str] | None = None
    with handle:
        reader = csv.reader(handle)
        try:
            for raw in reader:
                line = reader.line_num
                if not raw or all(not cell.strip() for cell in raw):
                    continue
                fields = [cell.strip() for cell in raw]
                if header is None:
                    header = _check_header(path, line, fields, expected_columns)
                    continue
                if len(fields) != len(header):
                    fail(path, f"zła liczba pól w wierszu: jest {len(fields)}, "
                               f"oczekiwano {len(header)}", line=line)
                for index, value in enumerate(fields, start=1):
                    if value == "":
                        fail(path, "brak wartości", line=line,
                             column=f"{index} ('{header[index - 1]}')")
                rows.append(Row(path, line, header, fields))
        except UnicodeDecodeError as e:
            fail(path, f"plik nie jest w UTF-8 ({e.reason})")
        except csv.Error as e:
            fail(path, f"błąd składni CSV: {e}", line=reader.line_num)
    if header is None:
        fail(path, "pusty plik (brak wiersza nagłówka)")
    return rows


def _check_header(path: Path, line: int, header: list[str], expected: Sequence[str]) -> list[str]:
    for index, name in enumerate(header, start=1):
        if name not in expected:
            fail(path, f"nieznana kolumna '{name}' (dozwolone: {', '.join(expected)})",
                 line=line, column=index)
        if header.count(name) > 1:
            fail(path, f"powtórzona kolumna '{name}'", line=line, column=index)
    for name in expected:
        if name not in header:
            fail(path, f"brakująca kolumna '{name}'", line=line)
    return header
