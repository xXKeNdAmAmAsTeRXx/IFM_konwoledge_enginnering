from pathlib import Path

from Radon.models.county import County
from Radon.models.description import Description
from Radon.parsing.util.csv_reader import read_table
from Radon.parsing.util.errors import fail
from Radon.parsing.util.values import parse_float

COUNTY_COLUMNS = ("county", "name", "lon", "lat", "area", "uranium")


def parse_counties(path: Path | str, description: Description) -> list[County]:
    """Parse hrabstwa.csv. Row order is kept: it is the county numbering in models."""
    path = Path(path)
    rows = read_table(path, COUNTY_COLUMNS)
    if not rows:
        fail(path, "brak hrabstw w pliku")
    counties: list[County] = []
    first_line: dict[str, int] = {}
    for row in rows:
        code = row["county"]
        if not (len(code) == 5 and code.isdigit()):
            row.fail("county", f"kod hrabstwa to pięć cyfr, jest: '{code}'")
        if not code.startswith(description.state.fips):
            row.fail("county", f"kod hrabstwa {code} spoza stanu "
                               f"{description.state.name} (FIPS {description.state.fips})")
        if code in first_line:
            row.fail("county", f"powtórzone hrabstwo {code} (pierwsze wystąpienie: "
                               f"linia {first_line[code]})")
        first_line[code] = row.line
        lon, lat = parse_float(row, "lon"), parse_float(row, "lat")
        if not -180 <= lon <= 180:
            row.fail("lon", f"długość geograficzna poza [-180, 180]: {lon}")
        if not -90 <= lat <= 90:
            row.fail("lat", f"szerokość geograficzna poza [-90, 90]: {lat}")
        area = parse_float(row, "area")
        if area <= 0:
            row.fail("area", f"powierzchnia musi być dodatnia: {area}")
        uranium = parse_float(row, "uranium")
        if uranium <= 0:
            row.fail("uranium", f"niedodatnie stężenie uranu: {uranium}")
        counties.append(County(code, row["name"], lon, lat, area, uranium))
    return counties
