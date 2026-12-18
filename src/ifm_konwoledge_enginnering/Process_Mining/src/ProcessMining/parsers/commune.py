import json
from pathlib import Path

from ProcessMining.models.Acitivities import Activities
from ProcessMining.models.Commune import Commune
from ProcessMining.parsers.common import duplicates
from ProcessMining.parsers.errors import DataError

REQUIRED_KEYS = [
    "meta",
    "activities",
    "start_activities",
    "end_activities",
    "channels",
    "departments",
    "system_accounts",
]
REQUIRED_META = ["name", "set"]


def parse_commune(path: Path) -> Commune:
    path = Path(path)
    data = json.loads(path.read_text(encoding="utf-8"))
    meta = data.get("meta") or {}

    missing = [f"{path}: missing or empty '{k}'" for k in REQUIRED_KEYS if not data.get(k)]
    missing += [f"{path}: missing or empty meta '{k}'" for k in REQUIRED_META if not meta.get(k)]
    if missing:
        raise DataError(missing)

    errors = []
    activities = [(a.get("code"), a.get("name")) for a in data["activities"]]
    if any(not code or not name for code, name in activities):
        errors.append(f"{path}: activity without code or name")
    for value in duplicates([code for code, _ in activities]):
        errors.append(f"{path}: duplicate activity code {value!r}")
    for value in duplicates([name for _, name in activities]):
        errors.append(f"{path}: duplicate activity name {value!r}")

    names = dict(activities)
    codes = {name: code for code, name in activities}

    for key in ["start_activities", "end_activities"]:
        for name in data[key]:
            if name not in codes:
                errors.append(f"{path}: {key} refers to unknown activity {name!r}")

    for key in ["channels", "departments", "system_accounts"]:
        for value in duplicates(data[key]):
            errors.append(f"{path}: duplicate {key} entry {value!r}")

    if errors:
        raise DataError(errors)

    return Commune(
        name=meta["name"],
        set=meta["set"],
        activities=Activities(names=names, codes=codes),
        startActivitiesCodes=[codes[name] for name in data["start_activities"]],
        endActivitiesCodes=[codes[name] for name in data["end_activities"]],
        channels=data["channels"],
        departments=data["departments"],
        systemAccounts=data["system_accounts"],
        resource="",
    )
