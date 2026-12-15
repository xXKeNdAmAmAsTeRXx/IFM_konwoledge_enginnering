from collections.abc import Collection
from pathlib import Path

from Radon.parsing.util.csv_reader import read_table

NEIGHBOR_COLUMNS = ("county1", "county2")


def parse_neighbors(path: Path | str, county_codes: Collection[str]) -> list[tuple[str, str]]:
    """Parse sasiedztwo.csv: each pair of neighbouring counties exactly once."""
    path = Path(path)
    pairs: list[tuple[str, str]] = []
    first_line: dict[frozenset, int] = {}
    for row in read_table(path, NEIGHBOR_COLUMNS):
        c1, c2 = row["county1"], row["county2"]
        for column, code in (("county1", c1), ("county2", c2)):
            if code not in county_codes:
                row.fail(column, f"nieznane hrabstwo '{code}' (brak w hrabstwa.csv)")
        if c1 == c2:
            row.fail("county2", f"hrabstwo {c1} sąsiaduje samo ze sobą")
        key = frozenset((c1, c2))
        if key in first_line:
            row.fail("county2", f"powtórzona para sąsiadów {c1}-{c2} (także w odwrotnej "
                                f"kolejności; pierwsze wystąpienie: linia {first_line[key]})")
        first_line[key] = row.line
        pairs.append((c1, c2))
    return pairs
