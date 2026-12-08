from dataclasses import dataclass, field


@dataclass(frozen=True)
class StateInfo:
    """State described by opis.json: two-letter code, name, two-digit FIPS."""

    code: str
    name: str
    fips: str


@dataclass(frozen=True)
class Description:
    """Content of opis.json. `meta` is kept for reports but never used by code."""

    state: StateInfo
    unit: str
    min_value: float
    action_level: float
    floor_levels: tuple[str, str]  # (reference level, other level)
    meta: dict = field(default_factory=dict)
