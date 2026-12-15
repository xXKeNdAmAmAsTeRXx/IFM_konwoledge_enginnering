import json

import pytest

from Radon.parsing.boundaries_parser import parse_boundaries

RING = [[0, 0], [1, 0], [1, 1], [0, 0]]


def collection(*features):
    return json.dumps({"type": "FeatureCollection", "features": list(features)})


def feature(code, kind="Polygon", coords=None):
    return {"type": "Feature", "id": code, "properties": {},
            "geometry": {"type": kind, "coordinates": coords if coords is not None else [RING]}}


def test_valid(write):
    path = write("g.geojson", collection(feature("27001"), feature("27003", "MultiPolygon", [[RING]])))
    assert set(parse_boundaries(path, {"27001", "27003"})) == {"27001", "27003"}


def test_county_without_boundary(write):
    path = write("g.geojson", collection(feature("27001")))
    with pytest.raises(ValueError, match="hrabstwo 27003 bez granic"):
        parse_boundaries(path, {"27001", "27003"})


def test_invalid_json_and_wrong_type(write):
    with pytest.raises(ValueError, match="niepoprawny JSON"):
        parse_boundaries(write("g.geojson", "{"), {"27001"})
    with pytest.raises(ValueError, match="FeatureCollection"):
        parse_boundaries(write("g.geojson", json.dumps({"type": "Feature"})), {"27001"})


def test_bad_geometry_reports_json_path(write):
    path = write("g.geojson", collection(feature("27001", coords=[[[0, 0], [1, "x"], [1, 1], [0, 0]]])))
    with pytest.raises(ValueError, match=r"\$\.features\[0\]\.geometry\.coordinates\[0\]\[1\]"):
        parse_boundaries(path, {"27001"})


def test_unknown_or_duplicated_id(write):
    with pytest.raises(ValueError, match="nieznanego hrabstwa"):
        parse_boundaries(write("g.geojson", collection(feature("99999"))), {"27001"})
    with pytest.raises(ValueError, match="powtórzona granica"):
        parse_boundaries(write("g.geojson", collection(feature("27001"), feature("27001"))), {"27001"})
