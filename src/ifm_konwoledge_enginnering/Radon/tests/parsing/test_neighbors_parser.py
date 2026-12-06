import pytest

from Radon.parsing.neighbors_parser import parse_neighbors

CODES = {"27001", "27003", "27005"}


def test_valid_pairs(write):
    path = write("s.csv", "county1,county2\n27001,27003\n27003,27005\n")
    assert parse_neighbors(path, CODES) == [("27001", "27003"), ("27003", "27005")]


def test_self_neighbour(write):
    with pytest.raises(ValueError, match="sąsiaduje samo ze sobą"):
        parse_neighbors(write("s.csv", "county1,county2\n27001,27001\n"), CODES)


def test_duplicate_pair_also_reversed(write):
    with pytest.raises(ValueError, match=r"linia 3.*powtórzona para"):
        parse_neighbors(write("s.csv", "county1,county2\n27001,27003\n27003,27001\n"), CODES)
    with pytest.raises(ValueError, match="powtórzona para"):
        parse_neighbors(write("s.csv", "county1,county2\n27001,27003\n27001,27003\n"), CODES)


def test_unknown_county(write):
    with pytest.raises(ValueError, match=r"nieznane hrabstwo '27999'.*"):
        parse_neighbors(write("s.csv", "county1,county2\n27001,27999\n"), CODES)
