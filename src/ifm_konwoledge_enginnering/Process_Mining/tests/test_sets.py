import pytest

from ProcessMining.parsers.sets import SETS_DIR, available_sets, resolve_set_dir


def test_number_and_name_resolve_to_same_folder():
    assert resolve_set_dir(39) == SETS_DIR / "k39"
    assert resolve_set_dir("k39") == SETS_DIR / "k39"
    assert resolve_set_dir(9) == SETS_DIR / "k09"


def test_all_forty_sets_are_available():
    assert available_sets() == [f"k{n:02d}" for n in range(1, 41)]


def test_unknown_number_lists_available_sets():
    with pytest.raises(ValueError, match="available: k01"):
        resolve_set_dir(99)


def test_invalid_name_is_rejected():
    with pytest.raises(ValueError, match="invalid set 'sample'"):
        resolve_set_dir("sample")
