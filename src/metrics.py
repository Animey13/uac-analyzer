"""Descriptive summaries for aggregate UAC reporting observations."""
from __future__ import annotations

import pandas as pd
from .data import COUNT_COLUMNS


def summarize_period(df: pd.DataFrame) -> dict[str, float | int | None]:
    """Summarize reported observations; sums are not estimates for missing days."""
    if df.empty:
        return {
            "reporting_days": 0, "calendar_days": 0, "missing_calendar_days": 0,
            "apprehended_sum": 0, "transferred_sum": 0, "discharged_sum": 0,
            "average_cbp_custody": None, "peak_cbp_custody": None,
            "average_hhs_care": None, "peak_hhs_care": None,
        }

    start, end = df["date"].min(), df["date"].max()
    calendar_days = int((end.normalize() - start.normalize()).days + 1)
    return {
        "reporting_days": int(df["date"].nunique()),
        "calendar_days": calendar_days,
        "missing_calendar_days": max(0, calendar_days - int(df["date"].nunique())),
        "apprehended_sum": int(df["apprehended"].sum()),
        "transferred_sum": int(df["transferred"].sum()),
        "discharged_sum": int(df["discharged"].sum()),
        "average_cbp_custody": float(df["cbp_custody"].mean()) if df["cbp_custody"].notna().any() else None,
        "peak_cbp_custody": float(df["cbp_custody"].max()) if df["cbp_custody"].notna().any() else None,
        "average_hhs_care": float(df["hhs_care"].mean()) if df["hhs_care"].notna().any() else None,
        "peak_hhs_care": float(df["hhs_care"].max()) if df["hhs_care"].notna().any() else None,
    }
