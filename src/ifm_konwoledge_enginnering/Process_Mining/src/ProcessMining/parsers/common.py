import csv
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

from ProcessMining.parsers.errors import DataError

TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"
NOT_A_GROUP = "EMPTY"
TEST_ACCOUNT = "test"


def read_rows(path: Path, columns: list[str]) -> list[tuple[int, dict]]:
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = set(columns) - set(reader.fieldnames or [])
        if missing:
            raise DataError([f"{path}: missing column(s) {sorted(missing)}"])
        return [(reader.line_num, row) for row in reader]


def require(row: dict, columns: list[str]) -> dict[str, str]:
    blank = [c for c in columns if not (row[c] or "").strip()]
    if blank:
        raise ValueError(f"missing {', '.join(blank)}")
    return {c: row[c].strip() for c in columns}


def parse_case_id(text: str) -> int:
    match = re.fullmatch(r"S(\d+)", text)
    if not match:
        raise ValueError(f"invalid CaseID {text!r}")
    return int(match[1])


def parse_timestamp(text: str) -> datetime:
    try:
        return datetime.strptime(text, TIMESTAMP_FORMAT)
    except ValueError:
        raise ValueError(f"invalid timestamp {text!r}") from None


def is_valid_resource(value: str, system_accounts: list[str]) -> bool:
    return (
        bool(re.fullmatch(r"U\d+", value))
        or value in system_accounts
        or value.lower() == TEST_ACCOUNT
    )


def is_test_account(value: str, system_accounts: list[str]) -> bool:
    return not re.fullmatch(r"U\d+", value) and value not in system_accounts


def check_known(value: str, allowed: list[str], what: str) -> None:
    if value not in allowed:
        raise ValueError(f"unknown {what} {value!r}")


def duplicates(values: list[str]) -> list[str]:
    return [value for value, count in Counter(values).items() if count > 1]
