import json

import pytest

from Radon.parsing.description_parser import parse_description


def test_valid_description(write, description_dict):
    d = parse_description(write("opis.json", json.dumps(description_dict)))
    assert d.state.fips == "27" and d.floor_levels == ("piwnica", "parter")
    assert d.min_value == 0.1 and d.action_level == 4.0


def test_invalid_json_reports_line_and_column(write):
    with pytest.raises(ValueError, match=r"linia 2, kolumna 10: niepoprawny JSON"):
        parse_description(write("opis.json", '{\n "meta": ,\n}'))


def test_unknown_top_level_field(write, description_dict):
    description_dict["extra"] = 1
    with pytest.raises(ValueError, match=r"\$\.extra: nieznane pole 'extra'"):
        parse_description(write("opis.json", json.dumps(description_dict)))


def test_unknown_nested_field(write, description_dict):
    description_dict["state"]["county"] = "x"
    with pytest.raises(ValueError, match=r"\$\.state\.county"):
        parse_description(write("opis.json", json.dumps(description_dict)))


def test_missing_field(write, description_dict):
    del description_dict["unit"]
    with pytest.raises(ValueError, match="brakujące pole 'unit'"):
        parse_description(write("opis.json", json.dumps(description_dict)))


def test_fewer_than_two_floor_levels(write, description_dict):
    description_dict["floor_levels"] = ["piwnica"]
    with pytest.raises(ValueError, match=r"\$\.floor_levels: mniej niż dwa poziomy"):
        parse_description(write("opis.json", json.dumps(description_dict)))


def test_more_than_two_floor_levels(write, description_dict):
    description_dict["floor_levels"] = ["a", "b", "c"]
    with pytest.raises(ValueError, match="więcej niż dwa"):
        parse_description(write("opis.json", json.dumps(description_dict)))


def test_bad_numbers(write, description_dict):
    for field, bad in (("min_value", -1), ("action_level", "4"), ("min_value", True)):
        d = json.loads(json.dumps(description_dict))
        d[field] = bad
        with pytest.raises(ValueError, match=rf"\$\.{field}"):
            parse_description(write("opis.json", json.dumps(d)))


def test_bad_fips(write, description_dict):
    description_dict["state"]["fips"] = "7"
    with pytest.raises(ValueError, match="FIPS"):
        parse_description(write("opis.json", json.dumps(description_dict)))
