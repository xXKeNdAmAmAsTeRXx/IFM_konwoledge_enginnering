import numpy as np
import pandas as pd

from ProcessMining.models.Commune import Commune
from ProcessMining.parsers.common import is_test_account

CASE = "case:concept:name"
ACTIVITY = "concept:name"
TIME = "time:timestamp"
RESOURCE = "org:resource"
RESPONSIBLE = "case:responsible"
CHANNEL = "case:channel"
DEPARTMENT = "case:department"

TOP_VARIANTS = 10
HISTOGRAM_BINS = 20
DAY_SECONDS = 86400


def compute_statistics(log_df: pd.DataFrame, commune: Commune, n_duplicate_events: int = 0) -> dict:
    events = log_df.sort_values([CASE, TIME], kind="stable")
    cases = events.groupby(CASE, sort=False).agg(
        events=(ACTIVITY, "size"),
        first=(TIME, "min"),
        last=(TIME, "max"),
        last_activity=(ACTIVITY, "last"),
        variant=(ACTIVITY, lambda codes: " > ".join(codes)),
        channel=(CHANNEL, "first"),
        department=(DEPARTMENT, "first"),
    )
    cases["duration"] = (cases["last"] - cases["first"]).dt.total_seconds() / DAY_SECONDS
    n_cases = len(cases)

    variant_counts = cases["variant"].value_counts().head(TOP_VARIANTS).reset_index()
    variant_counts.columns = ["variant", "cases"]
    variant_counts["share"] = variant_counts["cases"] / n_cases
    variant_counts["cumulative_share"] = variant_counts["share"].cumsum()

    positive = cases.loc[cases["duration"] > 0, "duration"]
    counts, edges = _histogram(positive)

    resources = log_df[RESOURCE]
    completed = cases["last_activity"].isin(commune.endActivitiesCodes)
    system_accounts = commune.systemAccounts
    test_events = resources.map(lambda value: is_test_account(value, system_accounts))
    test_cases = log_df.drop_duplicates(CASE)[RESPONSIBLE].map(
        lambda value: is_test_account(value, system_accounts)
    )
    data_quality = pd.DataFrame(
        {
            "check": ["duplicate_events", "test_account_events", "test_account_cases"],
            "count": [n_duplicate_events, int(test_events.sum()), int(test_cases.sum())],
        }
    )

    return {
        "n_cases": n_cases,
        "n_events": len(log_df),
        "n_duplicate_events": n_duplicate_events,
        "n_activities": log_df[ACTIVITY].nunique(),
        "n_employees": resources[~resources.isin(commune.systemAccounts)].nunique(),
        "period": (log_df[TIME].min(), log_df[TIME].max()),
        "events_per_case": _counts_frame(cases["events"], "events", n_cases),
        "n_variants": cases["variant"].nunique(),
        "top_variants": variant_counts,
        "n_completed_cases": int(completed.sum()),
        "n_incomplete_cases": int((~completed).sum()),
        "duration_histogram": {
            "unit": "days",
            "edges": edges.tolist(),
            "counts": counts.tolist(),
            "excluded_zero_duration": int((cases["duration"] <= 0).sum()),
        },
        "new_cases_per_month": _counts_frame(
            cases["first"].dt.strftime("%Y-%m"), "month", n_cases
        ),
        "channels": _counts_frame(cases["channel"], "channel", n_cases),
        "departments": _counts_frame(cases["department"], "department", n_cases),
        "data_quality": data_quality,
    }


def _histogram(durations: pd.Series) -> tuple[np.ndarray, np.ndarray]:
    if durations.empty:
        return np.array([], dtype=int), np.array([])
    low, high = durations.min(), durations.max()
    if low == high:
        low, high = low / 2, high * 2
    edges = np.logspace(np.log10(low), np.log10(high), HISTOGRAM_BINS + 1)
    counts, edges = np.histogram(durations, bins=edges)
    return counts, edges


def _counts_frame(values: pd.Series, name: str, n_cases: int) -> pd.DataFrame:
    counts = values.value_counts().sort_index().rename_axis(name).reset_index(name="cases")
    counts["share"] = counts["cases"] / n_cases
    return counts
