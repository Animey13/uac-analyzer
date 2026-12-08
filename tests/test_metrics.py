import pandas as pd

from src.metrics import summarize_period


def test_summary_reports_gaps_and_only_sums_observed_rows():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2024-01-01", "2024-01-03"]),
        "apprehended": [10, 20], "transferred": [7, 8], "discharged": [4, 5],
        "cbp_custody": [12, 14], "hhs_care": [100, 110],
    })
    result = summarize_period(df)
    assert result["reporting_days"] == 2
    assert result["calendar_days"] == 3
    assert result["missing_calendar_days"] == 1
    assert result["apprehended_sum"] == 30
    assert result["average_hhs_care"] == 105


def test_summary_counts_missing_dates_at_selected_interval_edges():
    df = pd.DataFrame({
        "date": pd.to_datetime(["2024-01-02", "2024-01-04"]),
        "apprehended": [10, 20], "transferred": [7, 8], "discharged": [4, 5],
        "cbp_custody": [12, 14], "hhs_care": [100, 110],
    })
    result = summarize_period(df, start="2024-01-01", end="2024-01-05")
    assert result["calendar_days"] == 5
    assert result["reporting_days"] == 2
    assert result["missing_calendar_days"] == 3


def test_daily_calendar_respects_selected_interval_bounds():
    from src.data import complete_daily_calendar
    df = pd.DataFrame({
        "date": pd.to_datetime(["2024-01-02", "2024-01-04"]),
        "apprehended": [10, 20],
    })
    result = complete_daily_calendar(df, start="2024-01-01", end="2024-01-05")
    assert len(result) == 5
    assert result["apprehended"].isna().sum() == 3
