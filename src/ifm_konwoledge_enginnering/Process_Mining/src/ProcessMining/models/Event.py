import datetime

from attr import dataclass


@dataclass
class Event:
    eventId: int
    caseId: int

    activity_code: str
    timeStamp: type
    resource: str
    group: str | None

