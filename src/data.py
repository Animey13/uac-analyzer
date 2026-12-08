"""Loading and validation for the aggregate UAC operational dataset."""
from __future__ import annotations

from pathlib import Path
import pandas as pd

REQUIRED_COLUMNS = {
    "Date": "date",
    "Children apprehended and placed in CBP custody*": "apprehended",
    "Children in CBP custody": "cbp_custody",
    "Children transferred out of CBP custody": "transferred",
    "Children in HHS Care": "hhs_care",
    "Children discharged from HHS Care": "discharged",
}
COUNT_COLUMNS = ["apprehended", "cbp_custody", "transferred", "hhs_care", "discharged"]


def load_uac_data(path: str | Path) -> pd.DataFrame:
    """Load, normalize, and validate source observations without imputing gaps.

    Missing numeric values remain NaN. Missing dates, duplicate dates, and
    negative counts fail loudly because silently repairing them could alter
    the reported operational history.
    """
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(f"UAC source dataset not found: {source}")

    raw = pd.read_csv(source)
    missing = [column for column in REQUIRED_COLUMNS if column not in raw.columns]
    if missing:
        raise ValueError(f"Source dataset is missing required columns: {missing}")

    # The published CSV contains fully empty trailing rows. Ignore only rows
    # that are empty across every source column; partially populated rows with
    # missing dates remain validation errors.
    raw = raw.dropna(how="all").copy()
    df = raw.rename(columns=REQUIRED_COLUMNS).copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    invalid_dates = int(df["date"].isna().sum())
    if invalid_dates:
        raise ValueError(f"Found {invalid_dates} rows with missing or invalid dates")

    for column in COUNT_COLUMNS:
        cleaned = df[column].astype("string").str.replace(",", "", regex=False).str.strip()
        parsed = pd.to_numeric(cleaned, errors="coerce")
        invalid_numeric = cleaned.notna() & cleaned.ne("") & parsed.isna()
        if invalid_numeric.any():
            examples = cleaned.loc[invalid_numeric].drop_duplicates().head(5).tolist()
            raise ValueError(f"Column {column!r} contains invalid non-empty numeric values: {examples}")
        df[column] = parsed
        negative_count = int((df[column] < 0).sum())
        if negative_count:
            raise ValueError(f"Column {column!r} contains {negative_count} negative counts")

    duplicate_dates = int(df["date"].duplicated().sum())
    if duplicate_dates:
        raise ValueError(f"Found {duplicate_dates} duplicate reporting dates; resolve them at source")

    return df.sort_values("date").reset_index(drop=True)


def complete_daily_calendar(df: pd.DataFrame, start=None, end=None) -> pd.DataFrame:
    """Return a daily-indexed view over optional bounds; gaps remain NaN, never zero."""
    if df.empty and (start is None or end is None):
        return df.copy()
    indexed = df.set_index("date").sort_index() if not df.empty else df.set_index("date")
    calendar_start = pd.Timestamp(start).normalize() if start is not None else indexed.index.min().normalize()
    calendar_end = pd.Timestamp(end).normalize() if end is not None else indexed.index.max().normalize()
    if calendar_start > calendar_end:
        raise ValueError("Calendar start date must not be after end date")
    calendar = pd.date_range(calendar_start, calendar_end, freq="D", name="date")
    return indexed.reindex(calendar).rename_axis("date").reset_index()


def missing_numeric_counts(df: pd.DataFrame) -> dict[str, int]:
    """Count missing/unparseable values in each operational measure."""
    return {column: int(df[column].isna().sum()) for column in COUNT_COLUMNS}
