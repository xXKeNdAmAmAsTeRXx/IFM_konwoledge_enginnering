from dataclasses import dataclass
from typing import List

from ProcessMining.models.Acitivities import Activities


@dataclass
class Commune:
    name: str
    set: str

    activities: Activities

    startActivitiesCodes: List[str]
    endActivitiesCodes: List[str]

    channels: List[str]
    departments: List[str]
    systemAccounts: List[str]

    resource: str
