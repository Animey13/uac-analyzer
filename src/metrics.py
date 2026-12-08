"""Descriptive summaries for aggregate UAC reporting observations."""
from __future__ import annotations

import pandas as pd


def summarize_period(df: pd.DataFrame, start=None, end=None) -> dict[str, float | int | None]:
    """Summarize observations within an explicitly selected calendar interval.

    Flow totals are sums over reported rows only. Missing calendar dates are
    counted against the selected date interval, including unreported dates at
    either edge of the selected interval.
    """
    if df.empty:
        return {
            "reporting_days": 0, "calendar_days": 0, "missing_calendar_days": 0,
            "apprehended_sum": None, "transferred_sum": None, "discharged_sum": None,
            "average_cbp_custody": None, "peak_cbp_custody": None,
            "average_hhs_care": None, "peak_hhs_care": None,
        }

    observed_start = pd.Timestamp(start).normalize() if start is not None else df["date"].min().normalize()
    observed_end = pd.Timestamp(end).normalize() if end is not None else df["date"].max().normalize()
    if observed_start > observed_end:
        raise ValueError("Selected start date must not be after end date")
    calendar_days = int((observed_end - observed_start).days + 1)
    reporting_days = int(df["date"].dt.normalize().nunique())

    def reported_total(column: str):
        total = df[column].sum(min_count=1)
        return None if pd.isna(total) else float(total)

    return {
        "reporting_days": reporting_days,
        "calendar_days": calendar_days,
        "missing_calendar_days": max(0, calendar_days - reporting_days),
        "apprehended_sum": reported_total("apprehended"),
        "transferred_sum": reported_total("transferred"),
        "discharged_sum": reported_total("discharged"),
        "average_cbp_custody": float(df["cbp_custody"].mean()) if df["cbp_custody"].notna().any() else None,
        "peak_cbp_custody": float(df["cbp_custody"].max()) if df["cbp_custody"].notna().any() else None,
        "average_hhs_care": float(df["hhs_care"].mean()) if df["hhs_care"].notna().any() else None,
        "peak_hhs_care": float(df["hhs_care"].max()) if df["hhs_care"].notna().any() else None,
    }
