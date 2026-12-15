import math
from collections.abc import Collection
from pathlib import Path

from Radon.parsing.util.errors import fail
from Radon.parsing.util.json_io import load_json


def parse_boundaries(path: Path | str, county_codes: Collection[str]) -> dict[str, dict]:
    """Parse granice.geojson into {county code: geometry}. Every county needs a boundary."""
    path = Path(path)
    doc = load_json(path)
    if not isinstance(doc, dict) or doc.get("type") != "FeatureCollection":
        fail(path, "oczekiwano FeatureCollection", json_path="$.type")
    features = doc.get("features")
    if not isinstance(features, list):
        fail(path, "brak listy features", json_path="$.features")
    boundaries: dict[str, dict] = {}
    for i, feature in enumerate(features):
        jp = f"$.features[{i}]"
        if not isinstance(feature, dict):
            fail(path, "oczekiwano obiektu Feature", json_path=jp)
        code = feature.get("id")
        if isinstance(code, int) and not isinstance(code, bool):
            code = str(code)
        if not isinstance(code, str):
            fail(path, "brak identyfikatora hrabstwa (id)", json_path=f"{jp}.id")
        if code not in county_codes:
            fail(path, f"granica nieznanego hrabstwa '{code}'", json_path=f"{jp}.id")
        if code in boundaries:
            fail(path, f"powtórzona granica hrabstwa {code}", json_path=f"{jp}.id")
        boundaries[code] = _geometry(path, feature.get("geometry"), f"{jp}.geometry")
    for code in county_codes:
        if code not in boundaries:
            fail(path, f"hrabstwo {code} bez granic w granice.geojson")
    return boundaries


def _geometry(path, geometry, jp) -> dict:
    if not isinstance(geometry, dict):
        fail(path, "brak geometrii", json_path=jp)
    kind, coords = geometry.get("type"), geometry.get("coordinates")
    cjp = f"{jp}.coordinates"
    if kind == "Polygon":
        _polygon(path, coords, cjp)
    elif kind == "MultiPolygon":
        if not isinstance(coords, list) or not coords:
            fail(path, "oczekiwano niepustej listy wielokątów", json_path=cjp)
        for i, polygon in enumerate(coords):
            _polygon(path, polygon, f"{cjp}[{i}]")
    else:
        fail(path, f"typ geometrii musi być Polygon lub MultiPolygon, jest: {kind!r}",
             json_path=f"{jp}.type")
    return geometry


def _polygon(path, rings, jp):
    if not isinstance(rings, list) or not rings:
        fail(path, "oczekiwano niepustej listy pierścieni", json_path=jp)
    for r, ring in enumerate(rings):
        if not isinstance(ring, list) or len(ring) < 4:
            fail(path, "pierścień ma mieć co najmniej 4 punkty", json_path=f"{jp}[{r}]")
        for p, point in enumerate(ring):
            ok = (isinstance(point, list) and len(point) >= 2
                  and all(isinstance(v, (int, float)) and not isinstance(v, bool)
                          and math.isfinite(v) for v in point[:2]))
            if not ok:
                fail(path, "punkt ma być parą liczb (długość, szerokość)",
                     json_path=f"{jp}[{r}][{p}]")
