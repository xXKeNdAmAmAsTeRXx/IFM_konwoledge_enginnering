import numpy as np
import pytest

pm = pytest.importorskip("pymc")

from Radon.algorithms.transforms import build_model_data  # noqa: E402
from Radon.models.house import DataPurpose  # noqa: E402
from Radon.network.RadonModel import RadonModel  # noqa: E402
from Radon.parsing.dataset_loader import load_dataset  # noqa: E402
from pathlib import Path  # noqa: E402

EXAMPLE_DIR = Path(__file__).resolve().parents[2] / "przyklad"


@pytest.fixture
def dataset():
    return load_dataset(EXAMPLE_DIR)


def test_models_use_all_counties_including_those_without_data(dataset):
    train = build_model_data(dataset, dataset.train)
    for build in (RadonModel.build_unpooled, RadonModel.build_partial):
        model = build(train).model
        assert len(model.coords["county"]) == 87  # 75 with data + 12 without
        assert len(model.coords["house"]) == 703


def test_free_variables_of_each_model(dataset):
    train = build_model_data(dataset, dataset.train)
    names = lambda m: {v.name for v in m.model.free_RVs}
    assert names(RadonModel.build_pooled(train)) == {"a", "beta", "sigma_y"}
    assert names(RadonModel.build_unpooled(train)) == {"a", "beta", "sigma_y"}
    assert names(RadonModel.build_partial(train, centered=True)) == {"mu_a", "sigma_a", "a", "beta", "sigma_y"}
    assert names(RadonModel.build_partial(train, centered=False)) == {"mu_a", "sigma_a", "z", "beta", "sigma_y"}


def test_prior_samples_have_county_dimension(dataset):
    train = build_model_data(dataset, dataset.train)
    prior = RadonModel.build_partial(train).sample_prior(draws=50, seed=1)
    assert np.asarray(prior.prior["a"].values).shape[-1] == 87


def test_fitting_on_test_data_is_refused(dataset):
    test = build_model_data(dataset, dataset.test)
    assert test.purpose is DataPurpose.Test
    with pytest.raises(ValueError, match="Test"):
        RadonModel.build_pooled(test).sample(draws=10, tune=10, chains=1)


def test_m3_and_m4_variables(dataset):
    train = build_model_data(dataset, dataset.train)
    m3 = {v.name for v in RadonModel.build_uranium(train).model.free_RVs}
    assert m3 == {"g0", "g1", "beta", "sigma_a", "z", "sigma_y"}
    m4 = RadonModel.build_varying_slopes(train)
    assert m4.varying_slopes and "z" in {v.name for v in m4.model.free_RVs}
    assert {"a", "b"} <= {v.name for v in m4.model.deterministics}
    assert list(m4.model.coords["effect"]) == ["a", "beta"]


def test_bym2_variables_and_all_counties(dataset):
    from Radon.algorithms.graph import build_adjacency
    from Radon.algorithms.spatial import icar_scaling_factor

    train = build_model_data(dataset, dataset.train)
    W = build_adjacency(dataset)
    s = icar_scaling_factor(W)
    names = lambda m: {v.name for v in m.model.free_RVs}
    bym2 = RadonModel.build_bym2(train, W, s)
    assert {"g0", "g1", "beta", "sigma_y", "sigma_b", "rho", "phi", "theta"} <= names(bym2)
    assert {"a", "b"} <= {v.name for v in bym2.model.deterministics}
    assert len(bym2.model.coords["county"]) == 87
    icar = RadonModel.build_bym2(train, W, s, pure_icar=True)
    assert "rho" not in names(icar) and "theta" not in names(icar) and icar.name == "ICAR"
    plain = RadonModel.build_bym2(train, W, s, use_uranium=False)
    assert "g1" not in names(plain) and plain.name == "BYM2 bez uranu"
