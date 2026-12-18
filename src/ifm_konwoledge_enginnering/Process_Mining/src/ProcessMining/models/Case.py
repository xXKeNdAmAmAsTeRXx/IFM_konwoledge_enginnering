from attr import dataclass


@dataclass
class Case:
    caseId: int

    channel: str
    department: str
    responsible: str
    deadline: type
