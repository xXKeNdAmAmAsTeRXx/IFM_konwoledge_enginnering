from dataclasses import dataclass, field
from pathlib import Path

import pm4py

from ProcessMining.parsers.commune import parse_commune
from ProcessMining.parsers.sets import resolve_set_dir
from ProcessMining.utils.benchmark import score_model

NORMATIVE_MODEL = "model_normatywny.pnml"


@dataclass
class BaseModel:
    net: object
    initial: object
    final: object
    name: str = ""
    params: dict = field(default_factory=dict)

    @classmethod
    def from_pnml(cls, path, name: str | None = None) -> "BaseModel":
        net, initial, final = pm4py.read_pnml(str(path))
        return cls(net, initial, final, name=name or Path(path).stem)

    @classmethod
    def from_set(cls, source) -> "BaseModel":
        directory = resolve_set_dir(source)
        commune = parse_commune(directory / "opis.json")
        model = cls.from_pnml(directory / NORMATIVE_MODEL, name=f"model normatywny {directory.name}")
        return model.relabel(commune.activities.codes)

    def relabel(self, mapping: dict) -> "BaseModel":
        for transition in self.net.transitions:
            if transition.label in mapping:
                transition.label = mapping[transition.label]
                transition.name = transition.label
        return self

    def benchmark(self, log) -> dict:
        return score_model(self, log)

    def draw(self, path, rankdir: str = "LR") -> Path:
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        pm4py.save_vis_petri_net(self.net, self.initial, self.final, str(path), rankdir=rankdir)
        return path
