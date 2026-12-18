import json

import pytest

from ProcessMining.parsers import DataError, parse_commune


def test_reads_name_and_set_from_meta_only(make_set):
    commune = parse_commune(make_set() / "opis.json")

    assert commune.name == "Test gmina"
    assert commune.set == "test"


def test_maps_activity_names_to_codes(make_set):
    commune = parse_commune(make_set() / "opis.json")

    assert commune.activities.name_to_code("T02 Check confirmation of receipt") == "T02"
    assert commune.activities.code_to_name("CR") == "Confirmation of receipt"
    assert commune.startActivitiesCodes == ["CR"]
    assert commune.endActivitiesCodes == ["T02"]


def test_parses_sample_data(sample_dir):
    commune = parse_commune(sample_dir / "opis.json")

    assert commune.name == "Gmina przykładowa"
    assert commune.startActivitiesCodes == ["CR"]
    assert commune.endActivitiesCodes == ["T05", "T10", "T15", "T20"]
    assert "admin1" in commune.systemAccounts


def test_duplicate_activity_code(make_set, opis_data):
    opis_data["activities"].append({"code": "CR", "name": "Other"})

    with pytest.raises(DataError, match="duplicate activity code 'CR'"):
        parse_commune(make_set(opis=opis_data) / "opis.json")


def test_duplicate_activity_name(make_set, opis_data):
    opis_data["activities"].append({"code": "X1", "name": "Confirmation of receipt"})

    with pytest.raises(DataError, match="duplicate activity name 'Confirmation of receipt'"):
        parse_commune(make_set(opis=opis_data) / "opis.json")


@pytest.mark.parametrize("key", ["channels", "departments", "system_accounts"])
def test_duplicate_list_entry(make_set, opis_data, key):
    opis_data[key].append(opis_data[key][0])

    with pytest.raises(DataError, match=f"duplicate {key} entry"):
        parse_commune(make_set(opis=opis_data) / "opis.json")


def test_start_activity_not_in_activities(make_set, opis_data):
    opis_data["start_activities"] = ["Nope"]

    with pytest.raises(DataError, match="start_activities refers to unknown activity 'Nope'"):
        parse_commune(make_set(opis=opis_data) / "opis.json")


@pytest.mark.parametrize("key", ["meta", "activities", "channels", "system_accounts"])
def test_missing_required_key(make_set, opis_data, key):
    del opis_data[key]

    with pytest.raises(DataError, match=f"missing or empty '{key}'"):
        parse_commune(make_set(opis=opis_data) / "opis.json")


def test_missing_meta_name(make_set, opis_data):
    del opis_data["meta"]["name"]

    with pytest.raises(DataError, match="missing or empty meta 'name'"):
        parse_commune(make_set(opis=opis_data) / "opis.json")


def test_collects_all_errors(make_set, opis_data):
    opis_data["activities"].append({"code": "CR", "name": "Other"})
    opis_data["channels"].append("Desk")
    opis_data["start_activities"] = ["Nope"]

    with pytest.raises(DataError) as error:
        parse_commune(make_set(opis=opis_data) / "opis.json")

    assert len(error.value.errors) == 3
