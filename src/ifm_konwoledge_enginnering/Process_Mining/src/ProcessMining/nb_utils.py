import textwrap

import matplotlib.pyplot as plt
import pandas as pd
from IPython.display import Markdown, display

TABLES = [
    ("Events per case", "events_per_case"),
    ("Top 10 variants", "top_variants"),
    ("New cases per month", "new_cases_per_month"),
    ("Channels", "channels"),
    ("Departments", "departments"),
]


def show_stats(stats: dict) -> None:
    summary = pd.Series(
        {
            "cases": stats["n_cases"],
            "events": stats["n_events"],
            "duplicate events dropped": stats["n_duplicate_events"],
            "activities": stats["n_activities"],
            "employees (without system accounts)": stats["n_employees"],
            "period start": stats["period"][0],
            "period end": stats["period"][1],
            "variants": stats["n_variants"],
            "completed cases": stats["n_completed_cases"],
            "incomplete cases": stats["n_incomplete_cases"],
        },
        name="value",
    )
    display(Markdown("**Summary**"))
    display(summary.to_frame())

    display(Markdown("**Data quality**"))
    display(stats["data_quality"])
    display(Markdown("**Data quality impact**"))
    display(stats["data_quality_impact"])
    display(Markdown("**Incomplete cases by last activity**"))
    display(stats["incomplete_last_activities"])
    display(Markdown("**System accounts activities**"))
    display(stats["system_account_activities"])

    for title, key in TABLES:
        display(Markdown(f"**{title}**"))
        display(stats[key])

    _plot_distributions(stats)
    _plot_variants(stats)
    plt.show()


def _plot_distributions(stats: dict) -> None:
    fig = plt.figure(figsize=(18, 9))
    grid = fig.add_gridspec(2, 3)
    ax_events = fig.add_subplot(grid[0, 0])
    ax_hist = fig.add_subplot(grid[0, 1])
    ax_departments = fig.add_subplot(grid[0, 2])
    ax_months = fig.add_subplot(grid[1, :2])
    ax_channels = fig.add_subplot(grid[1, 2])

    events = stats["events_per_case"]
    ax_events.bar(events["events"].astype(str), events["cases"])
    ax_events.set(title="Events per case", xlabel="events", ylabel="cases")

    histogram = stats["duration_histogram"]
    if histogram["counts"]:
        ax_hist.stairs(histogram["counts"], histogram["edges"], fill=True)
        ax_hist.set_xscale("log")
    else:
        ax_hist.text(0.5, 0.5, "no data", ha="center", va="center", transform=ax_hist.transAxes)
    ax_hist.set(title="Case duration (days, log scale)", xlabel=histogram["unit"], ylabel="cases")

    departments = stats["departments"]
    ax_departments.bar(departments["department"], departments["cases"])
    ax_departments.set(title="Departments", ylabel="cases")
    ax_departments.tick_params(axis="x", labelrotation=30)

    months = stats["new_cases_per_month"]
    ax_months.bar(months["month"], months["cases"])
    ax_months.set(title="New cases per month", ylabel="cases")
    ax_months.tick_params(axis="x", labelrotation=90)

    channels = stats["channels"]
    ax_channels.bar(channels["channel"], channels["cases"])
    ax_channels.set(title="Channels", ylabel="cases")
    ax_channels.tick_params(axis="x", labelrotation=30)

    fig.tight_layout()


def _plot_variants(stats: dict) -> None:
    variants = stats["top_variants"]
    positions = list(range(len(variants)))
    labels = [textwrap.fill(variant, width=80) for variant in variants["variant"]]

    fig, ax = plt.subplots(figsize=(14, 6))
    ax.barh(positions, variants["cases"])
    ax.set(title="Top 10 variants", xlabel="cases", yticks=positions, yticklabels=labels)
    ax.invert_yaxis()

    cumulative = ax.twiny()
    cumulative.plot(variants["cumulative_share"], positions, marker="o", color="C1")
    cumulative.set(xlim=(0, 1), xlabel="cumulative share")
    fig.tight_layout()
