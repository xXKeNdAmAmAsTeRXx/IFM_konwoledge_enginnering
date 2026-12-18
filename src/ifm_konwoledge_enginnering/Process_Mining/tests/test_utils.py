from pathlib import Path

import pandas as pd
import pytest

from ProcessMining.parsers import load_set
from ProcessMining.utils import (
    BaseModel,
    compare,
    discover_heuristic,
    discover_im,
    discover_imf,
    discover_imf_best,
)

SAMPLE_DIR = Path(__file__).resolve().parents[1] / "sample_data"
BENCHMARK_KEYS = {"przejścia", "dopasowanie", "pasujące przypadki [%]", "precyzja", "prostota"}


@pytest.fixture(scope="module")
def log():
    _, log_df, _, _ = load_set(SAMPLE_DIR)
    return log_df


def test_base_model_loads_normative_model_from_set(sample_dir):
    model = BaseModel.from_set(sample_dir)

    assert isinstance(model, BaseModel)
    assert len(model.net.transitions) > 0
    assert model.name.startswith("model normatywny")


def test_normative_model_fits_its_own_log(sample_dir, log):
    scores = BaseModel.from_set(sample_dir).benchmark(log)

    assert scores["dopasowanie"] > 0.5
    assert scores["pasujące przypadki [%]"] > 50


def test_benchmark_returns_metrics_in_range(sample_dir, log):
    scores = BaseModel.from_set(sample_dir).benchmark(log)

    assert set(scores) == BENCHMARK_KEYS
    assert 0 <= scores["dopasowanie"] <= 1
    assert 0 <= scores["precyzja"] <= 1
    assert 0 <= scores["prostota"] <= 1


def test_draw_saves_petri_net_image(sample_dir, tmp_path):
    path = BaseModel.from_set(sample_dir).draw(tmp_path / "out" / "net.png")

    assert path.is_file()
    assert path.stat().st_size > 0


def test_discover_im_returns_model(log):
    model = discover_im(log)

    assert isinstance(model, BaseModel)
    assert model.name == "IM"
    assert len(model.net.transitions) > 0


def test_discover_imf_stores_threshold(log):
    model = discover_imf(log, noise_threshold=0.2)

    assert model.name == "IMf (próg=0.2)"
    assert model.params == {"threshold": 0.2}


def test_discover_heuristic_returns_model(log):
    model = discover_heuristic(log)

    assert isinstance(model, BaseModel)
    assert len(model.net.transitions) > 0


def test_discover_imf_best_selects_threshold_from_grid(log):
    thresholds = (0.0, 0.5)

    model = discover_imf_best(log, thresholds=thresholds, folds=3)

    assert model.params["threshold"] in thresholds
    assert set(model.params["cv_scores"]) == set(thresholds)
    best = max(model.params["cv_scores"], key=model.params["cv_scores"].get)
    assert model.params["threshold"] == best


def test_compare_builds_table_per_model(sample_dir, log):
    models = {
        "normatywny": BaseModel.from_set(sample_dir),
        "IM": discover_im(log),
    }

    table = compare(models, log)

    assert isinstance(table, pd.DataFrame)
    assert list(table.index) == ["normatywny", "IM"]
    assert set(table.columns) == BENCHMARK_KEYS
