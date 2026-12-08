import numpy as np

from Radon.algorithms.transforms import build_model_data
from Radon.models.dataset import Dataset
from Radon.models.summary import (
    CountyCountSummary,
    CountyMean,
    DatasetSummary,
    FloorSummary,
)


def summarize(dataset: Dataset) -> DatasetSummary:
    """Descriptive statistics for task 4.1 (training data unless stated otherwise)."""
    desc = dataset.description
    train = build_model_data(dataset, dataset.train)
    test = build_model_data(dataset, dataset.test)
    n_counties = len(dataset.counties)
    n_train_j = np.bincount(train.county_idx, minlength=n_counties)
    n_test_j = np.bincount(test.county_idx, minlength=n_counties)
    has_train = n_train_j > 0
    counts = n_train_j[has_train]
    floors = []
    for code, level in enumerate(desc.floor_levels):
        mask = train.floor == code
        n = int(mask.sum())
        floors.append(FloorSummary(
            level=level,
            n=n,
            share=n / len(train.y),
            geometric_mean=float(np.exp(train.y[mask].mean())) if n else float("nan"),
            share_above_action=float((train.radon[mask] >= desc.action_level).mean())
            if n else float("nan"),
        ))
    return DatasetSummary(
        n_train=len(train.y),
        n_test=len(test.y),
        n_test_new_counties=int((~has_train[test.county_idx]).sum()),
        n_counties=n_counties,
        n_with_train=int(has_train.sum()),
        n_only_test=int(((~has_train) & (n_test_j > 0)).sum()),
        n_without_data=int(((~has_train) & (n_test_j == 0)).sum()),
        county_counts=CountyCountSummary(
            n_with_data=int(has_train.sum()),
            minimum=int(counts.min()),
            median=float(np.median(counts)),
            maximum=int(counts.max()),
            n_one_house=int((counts == 1).sum()),
            n_at_most_three=int((counts <= 3).sum()),
        ),
        floors=(floors[0], floors[1]),
    )


def county_means(dataset: Dataset) -> list[CountyMean]:
    """Raw mean of y and number of training houses for each county WITH training data."""
    train = build_model_data(dataset, dataset.train)
    n_counties = len(dataset.counties)
    n_j = np.bincount(train.county_idx, minlength=n_counties)
    sum_j = np.bincount(train.county_idx, weights=train.y, minlength=n_counties)
    return [
        CountyMean(c.code, c.name, int(n_j[j]), float(sum_j[j] / n_j[j]))
        for j, c in enumerate(dataset.counties)
        if n_j[j] > 0
    ]


def extreme_county_means(dataset: Dataset, k: int = 5) -> tuple[list[CountyMean], list[CountyMean]]:
    """(k lowest, k highest) raw county means of y; they usually have few houses."""
    ordered = sorted(county_means(dataset), key=lambda m: m.mean_y)
    return ordered[:k], ordered[::-1][:k]


def summary_table(s: DatasetSummary) -> list[tuple[str, str]]:
    """Rows (label, value) for a report table."""
    c, (b, g) = s.county_counts, s.floors
    rows = [
        ("domy uczące", str(s.n_train)),
        ("domy testowe", str(s.n_test)),
        ("domy testowe z nowych hrabstw", str(s.n_test_new_counties)),
        ("hrabstwa w stanie", str(s.n_counties)),
        ("hrabstwa z danymi uczącymi", str(s.n_with_train)),
        ("hrabstwa tylko w test.csv", str(s.n_only_test)),
        ("hrabstwa bez pomiarów", str(s.n_without_data)),
        ("domów w hrabstwie: min / mediana / maks", f"{c.minimum} / {c.median:g} / {c.maximum}"),
        ("hrabstwa z 1 domem", str(c.n_one_house)),
        ("hrabstwa z co najwyżej 3 domami", str(c.n_at_most_three)),
        ("odsetek pomiarów w piwnicy", f"{b.share:.1%}"),
    ]
    for f in (b, g):
        rows.append((f"{f.level}: średnia geometryczna [pCi/L]", f"{f.geometric_mean:.2f}"))
        rows.append((f"{f.level}: odsetek R >= próg działania", f"{f.share_above_action:.1%}"))
    return rows
