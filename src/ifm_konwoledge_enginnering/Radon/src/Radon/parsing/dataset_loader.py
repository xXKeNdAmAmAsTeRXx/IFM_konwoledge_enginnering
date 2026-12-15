from pathlib import Path

from Radon.models.dataset import Dataset
from Radon.models.house import DataPurpose
from Radon.parsing.boundaries_parser import parse_boundaries
from Radon.parsing.counties_parser import parse_counties
from Radon.parsing.description_parser import parse_description
from Radon.parsing.houses_parser import parse_houses
from Radon.parsing.neighbors_parser import parse_neighbors
from Radon.parsing.util.errors import fail

FILES = {
    "description": "opis.json",
    "train": "dane.csv",
    "test": "test.csv",
    "counties": "hrabstwa.csv",
    "neighbors": "sasiedztwo.csv",
    "boundaries": "granice.geojson",
}


def load_dataset(directory: Path | str) -> Dataset:
    """Load and validate a whole dataset directory (six files with standard names)."""
    directory = Path(directory)
    if not directory.is_dir():
        fail(directory, "to nie jest katalog z zestawem danych")
    path = {key: directory / name for key, name in FILES.items()}
    description = parse_description(path["description"])
    counties = parse_counties(path["counties"], description)
    codes = {c.code for c in counties}
    seen_ids: dict[int, str] = {}  # ids must be unique across dane.csv and test.csv
    train = parse_houses(path["train"], description, codes, DataPurpose.Train, seen_ids)
    test = parse_houses(path["test"], description, codes, DataPurpose.Test, seen_ids)
    if not train.houses:
        fail(path["train"], "brak domów uczących")
    return Dataset(
        description=description,
        counties=counties,
        train=train,
        test=test,
        neighbor_pairs=parse_neighbors(path["neighbors"], codes),
        boundaries=parse_boundaries(path["boundaries"], codes),
    )
