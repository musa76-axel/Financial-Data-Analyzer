"""data_cleaner.py
================
Data cleaning and validation for FinScope (Member 1).

Takes a DataFrame produced by ``data_manager.load_*`` and fixes common
data-quality problems: missing values, duplicate dates, invalid prices
and out-of-range rows.

Public API
----------
missing_summary(df)                 -> Series of missing counts per column
find_duplicate_dates(df)            -> DataFrame of duplicated-date rows
fill_missing(df, method, columns)   -> DataFrame
remove_invalid_rows(df)             -> DataFrame
filter_date_range(df, start, end)   -> DataFrame
clean_data(df, ...)                 -> DataFrame (full cleaning pipeline)
cleaning_report(before, after)      -> dict (before/after summary)
"""

from __future__ import annotations

import pandas as pd

from src.data_manager import NUMERIC_COLUMNS


def missing_summary(df: pd.DataFrame) -> pd.Series:
    """Return the number of missing values in each column."""
    return df.isna().sum()


def find_duplicate_dates(df: pd.DataFrame) -> pd.DataFrame:
    """Return every row whose Date appears more than once (both copies)."""
    if "Date" not in df.columns:
        return df.iloc[0:0].copy()
    return df[df["Date"].duplicated(keep=False)].sort_values("Date")


def fill_missing(
    df: pd.DataFrame,
    method: str | float = "ffill",
    columns: list[str] | None = None,
) -> pd.DataFrame:
    """Fill missing numeric values.

    ``method`` may be ``"ffill"`` (carry last value forward), ``"bfill"``
    (carry next value back) or a number used to fill every gap.
    """
    df = df.copy()
    cols = columns or [c for c in NUMERIC_COLUMNS if c in df.columns]
    if method == "ffill":
        df[cols] = df[cols].ffill()
    elif method == "bfill":
        df[cols] = df[cols].bfill()
    elif isinstance(method, (int, float)):
        df[cols] = df[cols].fillna(method)
    else:
        raise ValueError("method must be 'ffill', 'bfill' or a number.")
    return df


def remove_invalid_rows(
    df: pd.DataFrame,
    price_columns: list[str] | None = None,
) -> pd.DataFrame:
    """Drop rows with no date, missing/non-positive prices, or negative volume."""
    df = df.copy()
    if "Date" in df.columns:
        df = df[df["Date"].notna()]

    price_cols = price_columns or [
        c for c in ["Open", "High", "Low", "Close"] if c in df.columns
    ]
    for col in price_cols:
        df = df[df[col] > 0]

    if "Volume" in df.columns:
        df = df[df["Volume"] >= 0]

    return df.reset_index(drop=True)


def filter_date_range(
    df: pd.DataFrame,
    start: str | pd.Timestamp | None = None,
    end: str | pd.Timestamp | None = None,
) -> pd.DataFrame:
    """Keep only rows whose Date falls within [start, end] (inclusive)."""
    if "Date" not in df.columns:
        return df.copy()

    df = df.copy()
    mask = pd.Series(True, index=df.index)
    if start is not None:
        mask &= df["Date"] >= pd.Timestamp(start)
    if end is not None:
        mask &= df["Date"] <= pd.Timestamp(end)
    return df[mask].reset_index(drop=True)


def clean_data(
    df: pd.DataFrame,
    fill_method: str | float | None = None,
    remove_invalid: bool = True,
    keep: str = "last",
) -> pd.DataFrame:
    """Run the full cleaning pipeline and return a tidy DataFrame.

    1. Sort by Date.
    2. Remove duplicate dates (keep the last entry by default).
    3. Optionally fill missing values (``fill_method``).
    4. Drop invalid rows (missing/non-positive prices, negative volume).
    5. Reset the index.
    """
    out = df.copy()

    if "Date" in out.columns:
        out = out.sort_values("Date")
        out = out.drop_duplicates(subset=["Date"], keep=keep)

    if fill_method is not None:
        out = fill_missing(out, method=fill_method)

    if remove_invalid:
        out = remove_invalid_rows(out)

    return out.reset_index(drop=True)


def cleaning_report(before: pd.DataFrame, after: pd.DataFrame) -> dict:
    """Summarise what changed between the raw and cleaned DataFrames."""

    def _dups(d: pd.DataFrame) -> int | None:
        return int(d["Date"].duplicated().sum()) if "Date" in d.columns else None

    return {
        "rows_before": int(len(before)),
        "rows_after": int(len(after)),
        "rows_removed": int(len(before) - len(after)),
        "duplicates_before": _dups(before),
        "duplicates_after": _dups(after),
        "missing_before": {c: int(n) for c, n in missing_summary(before).items()},
        "missing_after": {c: int(n) for c, n in missing_summary(after).items()},
    }
