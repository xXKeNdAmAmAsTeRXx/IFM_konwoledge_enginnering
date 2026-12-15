import json

import pytest

RING = [[0, 0], [1, 0], [1, 1], [0, 0]]


def _feature(code):
    return {"type": "Feature", "id": code, "properties": {},
            "geometry": {"type": "Polygon", "coordinates": [RING]}}


@pytest.fixture
def small_dataset_dir(tmp_path, description_dict):
    """A complete valid dataset: 3 counties (27005 only in test.csv), 4 train + 2 test houses."""
    files = {
        "opis.json": json.dumps(description_dict),
        "hrabstwa.csv": "county,name,lon,lat,area,uranium\n"
                        "27001,A,-93.0,46.0,100,0.5\n27003,B,-93.5,45.5,200,1.0\n27005,C,-94.0,45.0,300,2.0\n",
        "dane.csv": "id,county,floor,radon\n1,27001,piwnica,4.0\n2,27001,parter,1.0\n"
                    "3,27003,piwnica,8.0\n4,27003,piwnica,0.0\n",
        "test.csv": "id,county,floor,radon\n5,27003,parter,2.0\n6,27005,piwnica,3.0\n",
        "sasiedztwo.csv": "county1,county2\n27001,27003\n27003,27005\n",
        "granice.geojson": json.dumps({"type": "FeatureCollection",
                                       "features": [_feature(c) for c in ("27001", "27003", "27005")]}),
    }
    for name, text in files.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path
