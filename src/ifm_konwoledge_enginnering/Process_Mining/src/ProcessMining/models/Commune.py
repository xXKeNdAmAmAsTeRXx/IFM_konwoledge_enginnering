from dataclasses import dataclass
from typing import List

from ProcessMining.models.Acitivities import Activities


@dataclass
class Commune:
    name: str
    set: str

    activities: Activities

    start_activities_codes: List[str]
    end_activities_codes: List[str]

    channels: List[str]
    departments: List[str]
    system_accounts: List[str]

    resource: str
