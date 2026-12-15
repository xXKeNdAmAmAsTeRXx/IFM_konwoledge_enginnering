import pytest

from Radon.parsing.counties_parser import parse_counties

HEADER = "county,name,lon,lat,area,uranium\n"


def test_valid_counties_keep_file_order(write, description):
    path = write("hrabstwa.csv", HEADER + "27003,B,-93.2,45.2,1096,0.4\n27001,A,-93.4,46.6,4718,0.5\n")
    counties = parse_counties(path, description)
    assert [c.code for c in counties] == ["27003", "27001"]
    assert counties[1].uranium == 0.5


def test_duplicate_county(write, description):
    path = write("hrabstwa.csv", HEADER + "27001,A,-93,46,10,0.5\n27001,B,-93,46,10,0.5\n")
    with pytest.raises(ValueError, match=r"linia 3.*powtórzone hrabstwo 27001.*linia 2"):
        parse_counties(path, description)


def test_county_outside_state(write, description):
    path = write("hrabstwa.csv", HEADER + "42001,A,-93,46,10,0.5\n")
    with pytest.raises(ValueError, match="spoza stanu"):
        parse_counties(path, description)


def test_non_positive_uranium(write, description):
    for value in ("0", "-0.3"):
        path = write("hrabstwa.csv", HEADER + f"27001,A,-93,46,10,{value}\n")
        with pytest.raises(ValueError, match=r"'uranium'\): niedodatnie stężenie uranu"):
            parse_counties(path, description)


def test_unknown_and_missing_column(write, description):
    path = write("hrabstwa.csv", "county,name,lon,lat,area,u\n27001,A,-93,46,10,0.5\n")
    with pytest.raises(ValueError, match="nieznana kolumna 'u'"):
        parse_counties(path, description)
    path = write("hrabstwa.csv", "county,name,lon,lat,area\n27001,A,-93,46,10\n")
    with pytest.raises(ValueError, match="brakująca kolumna 'uranium'"):
        parse_counties(path, description)


def test_wrong_number_of_fields_and_missing_value(write, description):
    path = write("hrabstwa.csv", HEADER + "27001,A,-93,46,10\n")
    with pytest.raises(ValueError, match=r"linia 2.*zła liczba pól"):
        parse_counties(path, description)
    path = write("hrabstwa.csv", HEADER + "27001,A,-93,46,10,\n")
    with pytest.raises(ValueError, match=r"'uranium'\): brak wartości"):
        parse_counties(path, description)
