import pytest

from Radon.parsing.util.csv_reader import read_table


def test_bom_blank_lines_and_whitespace(write):
    path = write("a.csv", "\ufeffa, b\n\n 1 , 2 \n\n")
    rows = read_table(path, ("a", "b"))
    assert len(rows) == 1 and rows[0]["b"] == "2" and rows[0].line == 3


def test_missing_file(tmp_path):
    with pytest.raises(ValueError, match="brak pliku"):
        read_table(tmp_path / "nie_ma.csv", ("a",))


def test_duplicate_column(write):
    with pytest.raises(ValueError, match="powtórzona kolumna 'a'"):
        read_table(write("a.csv", "a,a\n1,2\n"), ("a",))


def test_error_message_has_file_line_and_column(write):
    path = write("a.csv", "a,b\n1,2\n3,\n")
    with pytest.raises(ValueError) as e:
        read_table(path, ("a", "b"))
    assert "a.csv" in str(e.value) and "linia 3" in str(e.value) and "2 ('b')" in str(e.value)
