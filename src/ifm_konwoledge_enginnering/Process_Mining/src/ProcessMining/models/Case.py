from dataclasses import dataclass
from datetime import datetime


@dataclass
class Case:
    caseId: int

    channel: str
    department: str
    responsible: str
    deadline: datetime
