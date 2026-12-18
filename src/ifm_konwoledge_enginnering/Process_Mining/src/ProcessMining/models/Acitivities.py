from dataclasses import dataclass
from typing import Dict


@dataclass
class Activities:
    names: Dict[str, str]
    codes: Dict[str, str]

    def code_to_name(self, code: str) -> str | None:
        return self.names.get(code)

    def name_to_code(self, name: str) -> str | None:
        return self.codes.get(name)