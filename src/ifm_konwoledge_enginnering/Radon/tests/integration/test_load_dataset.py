from pathlib import Path

import numpy as np
import pytest

from Radon.algorithms.guards import require_train_data
from Radon.algorithms.summary import summarize
from Radon.algorithms.transforms import build_model_data
from Radon.models.house import DataPurpose
from Radon.parsing.dataset_loader import load_dataset

EXAMPLE_DIR = Path(__file__).resolve().parents[2] / "przyklad"


def test_parsers_to_model_data_flow(small_dataset_dir):
    ds = load_dataset(small_dataset_dir)
    assert ds.train.purpose is DataPurpose.Train and ds.test.purpose is DataPurpose.Test
    assert [c.code for c in ds.counties] == ["27001", "27003", "27005"]
    s = summarize(ds)
    assert (s.n_train, s.n_test, s.n_test_new_counties, s.n_only_test) == (4, 2, 1, 1)
    md = build_model_data(ds, ds.train)
    require_train_data(ds.train)
    assert len(md.u) == 3 and list(md.county_idx) == [0, 0, 1, 1]
    assert abs(md.y[3] - np.log(0.1)) < 1e-12  # the 0.0 measurement


def test_invalid_file_is_reported_with_file_and_line(small_dataset_dir):
    (small_dataset_dir / "dane.csv").write_text(
        "id,county,floor,radon\n1,27001,piwnica,4.0\n2,27001,parter,-1\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"dane\.csv, linia 3, kolumna 4 \('radon'\): ujemne"):
        load_dataset(small_dataset_dir)


def test_duplicate_id_between_train_and_test(small_dataset_dir):
    (small_dataset_dir / "test.csv").write_text(
        "id,county,floor,radon\n1,27003,parter,2.0\n", encoding="utf-8")
    with pytest.raises(ValueError, match=r"test\.csv.*powtórzony identyfikator domu 1.*dane\.csv"):
        load_dataset(small_dataset_dir)


def test_missing_file(small_dataset_dir):
    (small_dataset_dir / "sasiedztwo.csv").unlink()
    with pytest.raises(ValueError, match=r"sasiedztwo\.csv: brak pliku"):
        load_dataset(small_dataset_dir)


def test_county_without_boundary(small_dataset_dir):
    import json
    path = small_dataset_dir / "granice.geojson"
    doc = json.loads(path.read_text(encoding="utf-8"))
    doc["features"].pop()
    path.write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(ValueError, match="27005 bez granic"):
        load_dataset(small_dataset_dir)


def test_przyklad_matches_control_values_from_the_assignment():
    if not EXAMPLE_DIR.is_dir():
        pytest.skip("brak katalogu przyklad/")
    ds = load_dataset(EXAMPLE_DIR)
    s = summarize(ds)
    assert (s.n_train, s.n_test, s.n_test_new_counties) == (703, 216, 92)
    assert (s.n_counties, s.n_with_train, s.n_only_test, s.n_without_data) == (87, 75, 10, 2)
    # neighbours: 222 pairs, min 1, mean 5.103, max 9
    index = {c.code: i for i, c in enumerate(ds.counties)}
    degree = np.zeros(len(index), dtype=int)
    for a, b in ds.neighbor_pairs:
        degree[index[a]] += 1
        degree[index[b]] += 1
    assert len(ds.neighbor_pairs) == 222 and degree.min() == 1 and degree.max() == 9
    assert abs(degree.mean() - 5.103) < 5e-4
    # complete pooling by OLS, y ~ 1 + x: a = 1.3420, beta = -0.6901, sigma = 0.8959
    md = build_model_data(ds, ds.train)
    X = np.column_stack([np.ones_like(md.y), md.floor])
    coef, *_ = np.linalg.lstsq(X, md.y, rcond=None)
    sigma = np.sqrt(np.sum((md.y - X @ coef) ** 2) / (len(md.y) - 2))
    assert abs(coef[0] - 1.3420) < 5e-4 and abs(coef[1] + 0.6901) < 5e-4
    assert abs(sigma - 0.8959) < 5e-4


def test_przyklad_spatial_control_values_from_the_assignment():
    from Radon.algorithms.graph import build_adjacency, is_connected, restrict
    from Radon.algorithms.spatial import icar_scaling_factor, moran_permutation_test
    from Radon.algorithms.summary import county_means

    if not EXAMPLE_DIR.is_dir():
        pytest.skip("brak katalogu przyklad/")
    ds = load_dataset(EXAMPLE_DIR)
    W = build_adjacency(ds)
    assert is_connected(W) and abs(icar_scaling_factor(W) - 0.4309) < 5e-5
    u = np.log([c.uranium for c in ds.counties])
    r_u = moran_permutation_test(u, W, 999, np.random.default_rng(2026))
    assert abs(r_u.i_obs - 0.7502) < 5e-4 and r_u.p_value == 0.001 and r_u.n == 87
    means = {m.code: m.mean_y for m in county_means(ds)}  # 75 counties with training data
    mask = np.array([c.code in means for c in ds.counties])
    ybar = np.array([means[c.code] for c in ds.counties if c.code in means])
    r_y = moran_permutation_test(ybar, restrict(W, mask), 999, np.random.default_rng(2026))
    assert r_y.n == 75 and abs(r_y.i_obs - 0.3992) < 5e-4 and abs(r_y.expected + 0.0135) < 5e-4
    assert r_y.p_value <= 0.002
