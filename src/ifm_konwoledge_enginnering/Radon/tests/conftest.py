import json

import pytest

VALID_DESCRIPTION = {
    "meta": {"name": "toy", "description": "ignored"},
    "state": {"code": "MN", "name": "Minnesota", "fips": "27"},
    "unit": "pCi/L",
    "min_value": 0.1,
    "action_level": 4.0,
    "floor_levels": ["piwnica", "parter"],
}


@pytest.fixture
def description_dict():
    return json.loads(json.dumps(VALID_DESCRIPTION))


@pytest.fixture
def write(tmp_path):
    """write(name, text) -> path of a file in tmp_path."""

    def _write(name, text):
        path = tmp_path / name
        path.write_text(text, encoding="utf-8")
        return path

    return _write


@pytest.fixture
def description(write, description_dict):
    from Radon.parsing.description_parser import parse_description

    return parse_description(write("opis.json", json.dumps(description_dict)))
