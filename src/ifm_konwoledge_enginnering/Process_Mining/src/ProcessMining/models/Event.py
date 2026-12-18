from datetime import datetime
from dataclasses import dataclass


@dataclass
class Event:
    eventId: int
    caseId: int

    activityCode: str
    timeStamp: datetime
    resource: str
    group: str | None

