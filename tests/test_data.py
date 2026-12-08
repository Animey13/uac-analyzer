import pandas as pd
import pytest

from src.data import complete_daily_calendar, load_uac_data, missing_numeric_counts


COLUMNS = [
    "Date", "Children apprehended and placed in CBP custody*",
    "Children in CBP custody", "Children transferred out of CBP custody",
    "Children in HHS Care", "Children discharged from HHS Care",
]


def write_source(tmp_path, rows):
    path = tmp_path / "source.csv"
    pd.DataFrame(rows, columns=COLUMNS).to_csv(path, index=False)
    return path


def test_load_normalizes_commas_and_sorts_dates(tmp_path):
    path = write_source(tmp_path, [
        ["January 3, 2024", 3, 4, 2, "1,234", 1],
        ["January 1, 2024", 1, 2, 1, "1,200", 0],
    ])
    result = load_uac_data(path)
    assert result["date"].is_monotonic_increasing
    assert result.loc[1, "hhs_care"] == 1234


def test_missing_dates_fail_loudly(tmp_path):
    path = write_source(tmp_path, [[None, 1, 2, 1, "10", 0]])
    with pytest.raises(ValueError, match="invalid dates"):
        load_uac_data(path)


def test_duplicate_dates_fail_loudly(tmp_path):
    row = ["January 1, 2024", 1, 2, 1, "10", 0]
    path = write_source(tmp_path, [row, row])
    with pytest.raises(ValueError, match="duplicate reporting dates"):
        load_uac_data(path)


def test_negative_counts_fail_loudly(tmp_path):
    path = write_source(tmp_path, [["January 1, 2024", -1, 2, 1, "10", 0]])
    with pytest.raises(ValueError, match="negative counts"):
        load_uac_data(path)


def test_missing_numeric_values_are_preserved(tmp_path):
    path = write_source(tmp_path, [["January 1, 2024", 1, 2, 1, "", 0]])
    result = load_uac_data(path)
    assert pd.isna(result.loc[0, "hhs_care"])
    assert missing_numeric_counts(result)["hhs_care"] == 1


def test_calendar_gaps_remain_missing_not_zero():
    df = pd.DataFrame({"date": pd.to_datetime(["2024-01-01", "2024-01-03"]), "apprehended": [2, 4]})
    result = complete_daily_calendar(df)
    assert len(result) == 3
    assert pd.isna(result.loc[1, "apprehended"])


def test_fully_empty_rows_are_ignored(tmp_path):
    valid = ["January 1, 2024", 1, 2, 1, "10", 0]
    empty = [None, None, None, None, None, None]
    path = write_source(tmp_path, [valid, empty, empty])
    result = load_uac_data(path)
    assert len(result) == 1
    assert result.loc[0, "apprehended"] == 1


def test_invalid_nonempty_numeric_values_fail_loudly(tmp_path):
    path = write_source(tmp_path, [["January 1, 2024", "not-a-count", 2, 1, "10", 0]])
    with pytest.raises(ValueError, match="invalid non-empty numeric"):
        load_uac_data(path)
