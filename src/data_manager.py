"""data_manager.py
================
Data importing and basic validation for FinScope (Member 1).

This module is responsible for turning a CSV or Excel file into a clean,
predictable pandas DataFrame that every other module can rely on:

    Date       -> datetime64
    Open/High/Low/Close/Volume -> numeric (float)
    rows sorted by Date (oldest first)
    duplicate dates removed

Public API
----------
load_csv(filepath)              -> DataFrame
load_excel(filepath, sheet_name) -> DataFrame
load_data(filepath)             -> DataFrame  (auto-detects .csv / .xlsx / .xls)
validate_data(df)               -> dict       (a data-quality report)

Note: JSE prices from Yahoo are in South African cents (ZAC).
      Divide by 100 to display Rand. This module keeps the raw values.
"""

from __future__ import annotations

import os

import pandas as pd

# The columns every market dataset must contain (the app's data contract).
REQUIRED_COLUMNS = ["Date", "Open", "High", "Low", "Close", "Volume"]

# Numeric columns we coerce to numbers.
NUMERIC_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


class DataValidationError(ValueError):
    """Raised when a dataset is missing required columns."""


def _normalise_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Trim whitespace and title-case column names (e.g. ' close ' -> 'Close')."""
    df = df.copy()
    df.columns = [str(c).strip().title() for c in df.columns]
    return df


def _coerce_types(df: pd.DataFrame) -> pd.DataFrame:
    """Parse Date to datetime and coerce price/volume columns to numbers."""
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def _prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Shared pipeline: normalise -> validate -> clean -> sort."""
    df = _normalise_columns(df)

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(
            f"Missing required column(s): {missing}. "
            f"Expected columns: {REQUIRED_COLUMNS}."
        )

    df = _coerce_types(df)

    # A row without a valid date is useless for time-series analysis.
    df = df.dropna(subset=["Date"]).sort_values("Date")
    # If the same date appears twice, keep the most recent entry.
    df = df.drop_duplicates(subset=["Date"], keep="last").reset_index(drop=True)

    # Put the contract columns first, keep any extras after them.
    ordered = REQUIRED_COLUMNS + [c for c in df.columns if c not in REQUIRED_COLUMNS]
    return df[ordered]


def load_csv(filepath: str) -> pd.DataFrame:
    """Load a market CSV file and return a clean, sorted DataFrame.

    Parameters
    ----------
    filepath : str
        Path to a CSV file with Date, Open, High, Low, Close, Volume columns.

    Raises
    ------
    FileNotFoundError
        If the file does not exist.
    DataValidationError
        If a required column is missing.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    df = pd.read_csv(filepath)
    return _prepare(df)


def load_excel(filepath: str, sheet_name: int | str = 0) -> pd.DataFrame:
    """Load a market Excel (.xlsx/.xls) file and return a clean DataFrame."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")
    df = pd.read_excel(filepath, sheet_name=sheet_name)
    return _prepare(df)


def load_data(filepath: str, sheet_name: int | str = 0) -> pd.DataFrame:
    """Load a CSV or Excel file, choosing the reader by file extension."""
    ext = os.path.splitext(str(filepath))[1].lower()
    if ext == ".csv":
        return load_csv(filepath)
    if ext in (".xlsx", ".xls"):
        return load_excel(filepath, sheet_name=sheet_name)
    raise ValueError(
        f"Unsupported file type '{ext}'. Use .csv, .xlsx or .xls."
    )


def validate_data(df: pd.DataFrame) -> dict:
    """Return a data-quality report for a (cleaned) market DataFrame.

    The report is a plain dict so it is easy to show on the dashboard or in tests.
    """
    has_date = "Date" in df.columns
    report: dict = {
        "rows": int(len(df)),
        "columns": list(df.columns),
        "missing_required": [c for c in REQUIRED_COLUMNS if c not in df.columns],
        "missing_values": {c: int(n) for c, n in df.isna().sum().items()},
        "duplicate_dates": int(df["Date"].duplicated().sum()) if has_date else None,
        "date_min": None,
        "date_max": None,
        "non_numeric": [
            c
            for c in NUMERIC_COLUMNS
            if c in df.columns and not pd.api.types.is_numeric_dtype(df[c])
        ],
    }
    if has_date and df["Date"].notna().any():
        report["date_min"] = str(df["Date"].min().date())
        report["date_max"] = str(df["Date"].max().date())
    return report
