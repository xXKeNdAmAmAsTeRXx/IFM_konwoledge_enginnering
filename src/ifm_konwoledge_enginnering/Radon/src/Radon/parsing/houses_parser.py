from collections.abc import Collection
from pathlib import Path

from Radon.models.description import Description
from Radon.models.house import DataPurpose, House, HouseData
from Radon.parsing.util.csv_reader import read_table
from Radon.parsing.util.values import parse_float, parse_int

HOUSE_COLUMNS = ("id", "county", "floor", "radon")


def parse_houses(
    path: Path | str,
    description: Description,
    county_codes: Collection[str],
    purpose: DataPurpose,
    seen_ids: dict[int, str],
) -> HouseData:
    """Parse dane.csv or test.csv.

    `seen_ids` maps house id -> "file, line" of its first occurrence. Pass the same dict
    for dane.csv and test.csv: ids must be unique across both files.
    """
    path = Path(path)
    level_code = {level: i for i, level in enumerate(description.floor_levels)}
    houses: list[House] = []
    for row in read_table(path, HOUSE_COLUMNS):
        house_id = parse_int(row, "id")
        if house_id <= 0:
            row.fail("id", f"identyfikator domu musi być dodatni: {house_id}")
        if house_id in seen_ids:
            row.fail("id", f"powtórzony identyfikator domu {house_id} "
                           f"(pierwsze wystąpienie: {seen_ids[house_id]})")
        seen_ids[house_id] = row.location()
        county = row["county"]
        if county not in county_codes:
            row.fail("county", f"nieznane hrabstwo '{county}' (brak w hrabstwa.csv)")
        level = row["floor"]
        if level not in level_code:
            row.fail("floor", f"nieznany poziom piętra '{level}' "
                              f"(dozwolone: {', '.join(description.floor_levels)})")
        radon = parse_float(row, "radon")
        if radon < 0:
            row.fail("radon", f"ujemne stężenie: {radon}")
        houses.append(House(house_id, county, level_code[level], radon))
    return HouseData(purpose, houses)
