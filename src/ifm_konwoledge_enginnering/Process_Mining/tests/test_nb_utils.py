import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pytest

from ProcessMining.nb_utils import show_stats
from ProcessMining.parsers import load_set


@pytest.fixture
def stats(sample_dir):
    with pytest.warns(UserWarning, match="duplicate event dropped"):
        _, _, _, stats = load_set(sample_dir)
    return stats


@pytest.mark.filterwarnings("ignore:FigureCanvasAgg is non-interactive")
def test_show_stats_draws_distribution_and_variant_figures(stats):
    show_stats(stats)

    distributions, variants = (plt.figure(number) for number in plt.get_fignums())
    histogram = next(ax for ax in distributions.axes if ax.get_title() == "Case duration (days, log scale)")
    assert histogram.get_xscale() == "log"
    assert len(distributions.axes) == 5
    assert variants.axes[0].get_title() == "Top 10 variants"
    plt.close("all")
