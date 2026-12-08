import pandas as pd
import pytest
from src.analytics import build_monthly_summary, detect_rolling_anomalies

def data():
    dates = pd.to_datetime(["2025-01-01","2025-01-03","2025-01-05"] +
                           [f"2025-02-{d:02d}" for d in range(1,18,2)])
    vals = [10] * len(dates)
    return pd.DataFrame({"date": dates, "apprehended": vals, "transferred": vals,
        "discharged": vals, "cbp_custody": [20]*len(vals), "hhs_care": [100]*len(vals)})

def test_monthly_summary_reports_coverage_and_reported_totals():
    result = build_monthly_summary(data())
    jan = result.loc[result.month == "2025-01"].iloc[0]
    feb = result.loc[result.month == "2025-02"].iloc[0]
    assert jan.reported_observations == 3
    assert jan.calendar_days_in_observed_span == 5
    assert jan.missing_dates_in_observed_span == 2
    assert feb.reported_observations == 9
    assert feb.apprehended_total == 90

def test_empty_monthly_summary_has_schema():
    result = build_monthly_summary(data().iloc[:0])
    assert result.empty and "reported_observations" in result.columns

def test_anomaly_uses_only_prior_observations():
    frame = data()
    frame.loc[len(frame)-1, "apprehended"] = 1000
    result = detect_rolling_anomalies(frame, columns=("apprehended",), window=10, min_periods=5)
    assert len(result) == 1
    assert result.iloc[0].observed_value == 1000

def test_invalid_window_rejected():
    with pytest.raises(ValueError):
        detect_rolling_anomalies(data(), window=3, min_periods=4)
