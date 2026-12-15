import math
import re
from pathlib import Path

from Radon.models.description import Description, StateInfo
from Radon.parsing.util.errors import fail
from Radon.parsing.util.json_io import load_json

_TOP_FIELDS = ("meta", "state", "unit", "min_value", "action_level", "floor_levels")
_STATE_FIELDS = ("code", "name", "fips")


def parse_description(path: Path | str) -> Description:
    """Parse opis.json. Unknown and missing fields are errors; `meta` is kept, not used."""
    path = Path(path)
    doc = load_json(path)
    _check_object(path, doc, "$", _TOP_FIELDS)
    _check_object(path, doc["meta"], "$.meta", None)
    state = doc["state"]
    _check_object(path, state, "$.state", _STATE_FIELDS)
    code = _string(path, state["code"], "$.state.code")
    if not re.fullmatch(r"[A-Z]{2}", code):
        fail(path, f"kod stanu to dwie wielkie litery, jest: '{code}'", json_path="$.state.code")
    name = _string(path, state["name"], "$.state.name")
    fips = _string(path, state["fips"], "$.state.fips")
    if not re.fullmatch(r"\d{2}", fips):
        fail(path, f"kod FIPS to dwie cyfry, jest: '{fips}'", json_path="$.state.fips")
    return Description(
        state=StateInfo(code=code, name=name, fips=fips),
        unit=_string(path, doc["unit"], "$.unit"),
        min_value=_positive_number(path, doc["min_value"], "$.min_value"),
        action_level=_positive_number(path, doc["action_level"], "$.action_level"),
        floor_levels=_floor_levels(path, doc["floor_levels"]),
        meta=doc["meta"],
    )


def _check_object(path, value, json_path, allowed):
    if not isinstance(value, dict):
        fail(path, "oczekiwano obiektu JSON", json_path=json_path)
    if allowed is None:
        return
    for key in value:
        if key not in allowed:
            fail(path, f"nieznane pole '{key}' (dozwolone: {', '.join(allowed)})",
                 json_path=f"{json_path}.{key}")
    for key in allowed:
        if key not in value:
            fail(path, f"brakujące pole '{key}'", json_path=json_path)


def _string(path, value, json_path) -> str:
    if not isinstance(value, str) or not value.strip():
        fail(path, "oczekiwano niepustego napisu", json_path=json_path)
    return value


def _positive_number(path, value, json_path) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        fail(path, "oczekiwano liczby", json_path=json_path)
    if not math.isfinite(value) or value <= 0:
        fail(path, f"oczekiwano liczby dodatniej, jest: {value}", json_path=json_path)
    return float(value)


def _floor_levels(path, value) -> tuple[str, str]:
    json_path = "$.floor_levels"
    if not isinstance(value, list):
        fail(path, "oczekiwano listy", json_path=json_path)
    if len(value) < 2:
        fail(path, f"mniej niż dwa poziomy floor_levels (jest {len(value)})", json_path=json_path)
    if len(value) > 2:
        fail(path, f"więcej niż dwa poziomy floor_levels (jest {len(value)}); "
                   "model koduje piętro jako 0/1", json_path=json_path)
    for i, level in enumerate(value):
        _string(path, level, f"{json_path}[{i}]")
    if value[0] == value[1]:
        fail(path, "poziomy floor_levels muszą być różne", json_path=json_path)
    return (value[0], value[1])
