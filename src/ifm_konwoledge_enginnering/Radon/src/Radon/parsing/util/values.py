import math
import re

from Radon.parsing.util.csv_reader import Row

_FLOAT_RE = re.compile(r"^[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?$")
_INT_RE = re.compile(r"^[+-]?\d+$")


def parse_float(row: Row, column: str) -> float:
    """Finite real number from a CSV cell, or DataFormatError pointing at the cell."""
    text = row[column]
    if not _FLOAT_RE.match(text):
        row.fail(column, f"wartość nieliczbowa: '{text}'")
    value = float(text)
    if not math.isfinite(value):
        row.fail(column, f"wartość spoza zakresu liczb: '{text}'")
    return value


def parse_int(row: Row, column: str) -> int:
    text = row[column]
    if not _INT_RE.match(text):
        row.fail(column, f"oczekiwano liczby całkowitej, jest: '{text}'")
    return int(text)
