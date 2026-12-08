"""Reproducible descriptive analytics for irregular aggregate reports."""
from __future__ import annotations
import numpy as np
import pandas as pd

FLOW_COLUMNS = ("apprehended", "transferred", "discharged")
SNAPSHOT_COLUMNS = ("cbp_custody", "hhs_care")

def build_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize reported rows by month; never impute unreported dates."""
    cols = ["month", "reported_observations", "calendar_days_in_observed_span",
            "missing_dates_in_observed_span", "apprehended_total", "transferred_total",
            "discharged_total", "cbp_custody_mean", "cbp_custody_peak",
            "hhs_care_mean", "hhs_care_peak"]
    if df.empty:
        return pd.DataFrame(columns=cols)
    work = df.copy()
    work["date"] = pd.to_datetime(work["date"], errors="raise")
    work = work.sort_values("date")
    first, last = work.date.min().normalize(), work.date.max().normalize()
    work["month"] = work.date.dt.to_period("M")
    rows = []
    for month, group in work.groupby("month", sort=True):
        lo, hi = max(first, month.start_time.normalize()), min(last, month.end_time.normalize())
        days = int((hi - lo).days + 1)
        row = {"month": str(month), "reported_observations": int(group.date.nunique()),
               "calendar_days_in_observed_span": days,
               "missing_dates_in_observed_span": max(0, days-int(group.date.nunique()))}
        for col in FLOW_COLUMNS:
            total = group[col].sum(min_count=1)
            row[f"{col}_total"] = None if pd.isna(total) else float(total)
        for col in SNAPSHOT_COLUMNS:
            row[f"{col}_mean"] = float(group[col].mean()) if group[col].notna().any() else None
            row[f"{col}_peak"] = float(group[col].max()) if group[col].notna().any() else None
        rows.append(row)
    return pd.DataFrame(rows, columns=cols)

def detect_rolling_anomalies(df: pd.DataFrame, columns: tuple[str, ...] = FLOW_COLUMNS + SNAPSHOT_COLUMNS,
                             window: int = 30, min_periods: int = 10, threshold: float = 3.5) -> pd.DataFrame:
    """Past-only rolling median/MAD screen; window counts reported observations, not days."""
    if window < 2 or min_periods < 2 or min_periods > window:
        raise ValueError("Require window >= 2 and 2 <= min_periods <= window")
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    missing = [c for c in columns if c not in df.columns]
    if missing or "date" not in df.columns:
        raise ValueError(f"Missing required columns: {missing or ['date']}")
    work = df.sort_values("date").reset_index(drop=True)
    found = []
    for col in columns:
        values = pd.to_numeric(work[col], errors="coerce")
        prior = values.shift(1)
        med = prior.rolling(window, min_periods=min_periods).median()
        mad = prior.rolling(window, min_periods=min_periods).apply(
            lambda x: float(np.median(np.abs(x-np.median(x)))), raw=True)
        delta = values-med
        score = 0.6745*delta/mad.replace(0, np.nan)
        zero_mad = mad.eq(0) & delta.ne(0) & med.notna() & values.notna()
        mask = (score.abs() >= threshold) | zero_mad
        if mask.any():
            found.append(pd.DataFrame({
                "date": work.loc[mask, "date"].values, "metric": col,
                "observed_value": values.loc[mask].values,
                "prior_rolling_median": med.loc[mask].values,
                "prior_rolling_mad": mad.loc[mask].values,
                "robust_z_score": score.loc[mask].values,
                "method": f"past_{window}_reported_observations_median_mad"}))
    cols_out = ["date","metric","observed_value","prior_rolling_median","prior_rolling_mad","robust_z_score","method"]
    if not found:
        return pd.DataFrame(columns=cols_out)
    return pd.concat(found, ignore_index=True).sort_values(["date","metric"]).reset_index(drop=True)
