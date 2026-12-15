import pytest

from Radon.models.house import DataPurpose
from Radon.parsing.houses_parser import parse_houses

CODES = {"27001", "27003"}
HEADER = "id,county,floor,radon\n"


def parse(write, description, body, seen=None, name="dane.csv", header=HEADER):
    return parse_houses(write(name, header + body), description, CODES,
                        DataPurpose.Train, {} if seen is None else seen)


def test_valid_houses_and_floor_coding(write, description):
    data = parse(write, description, "1,27001,piwnica,3.2\n2,27003,parter,0.0\n")
    assert [h.floor for h in data.houses] == [0, 1]
    assert data.houses[1].radon == 0.0 and data.purpose is DataPurpose.Train


def test_columns_in_any_order(write, description):
    data = parse(write, description, "3.2,piwnica,27001,1\n", header="radon,floor,county,id\n")
    assert data.houses[0].id == 1 and data.houses[0].radon == 3.2


def test_duplicate_id_within_file(write, description):
    with pytest.raises(ValueError, match=r"linia 3.*powtórzony identyfikator domu 1"):
        parse(write, description, "1,27001,piwnica,3\n1,27003,parter,2\n")


def test_duplicate_id_across_files(write, description):
    seen = {}
    parse(write, description, "1,27001,piwnica,3\n", seen)
    with pytest.raises(ValueError, match=r"test\.csv.*powtórzony.*dane\.csv, linia 2"):
        parse(write, description, "1,27003,parter,2\n", seen, name="test.csv")


def test_unknown_county_and_floor(write, description):
    with pytest.raises(ValueError, match="nieznane hrabstwo '99999'"):
        parse(write, description, "1,99999,piwnica,3\n")
    with pytest.raises(ValueError, match="nieznany poziom piętra 'strych'"):
        parse(write, description, "1,27001,strych,3\n")


def test_negative_and_non_numeric_radon(write, description):
    with pytest.raises(ValueError, match="ujemne stężenie"):
        parse(write, description, "1,27001,piwnica,-1.5\n")
    for bad in ("abc", "nan", "1_0", "1e999"):
        with pytest.raises(ValueError, match="radon"):
            parse(write, description, f"1,27001,piwnica,{bad}\n")


def test_bad_ids(write, description):
    for bad in ("0", "-3", "1.5", "x"):
        with pytest.raises(ValueError, match="'id'"):
            parse(write, description, f"{bad},27001,piwnica,3\n")


def test_empty_value_and_wrong_field_count(write, description):
    with pytest.raises(ValueError, match="brak wartości"):
        parse(write, description, "1,,piwnica,3\n")
    with pytest.raises(ValueError, match="zła liczba pól"):
        parse(write, description, "1,27001,piwnica,3,7\n")


def test_empty_file(write, description):
    with pytest.raises(ValueError, match="pusty plik"):
        parse_houses(write("dane.csv", ""), description, CODES, DataPurpose.Train, {})
