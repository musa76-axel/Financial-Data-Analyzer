"""Unit tests for src/data_cleaner.py (Member 1)."""

import numpy as np
import pandas as pd
import pytest

from src.data_cleaner import (
    clean_data,
    cleaning_report,
    fill_missing,
    filter_date_range,
    find_duplicate_dates,
    missing_summary,
    remove_invalid_rows,
)


def make_df():
    return pd.DataFrame(
        {
            "Date": pd.to_datetime(
                ["2020-01-01", "2020-01-02", "2020-01-02", "2020-01-03"]
            ),
            "Open": [1.0, 2.0, 2.0, 3.0],
            "High": [1.0, 2.0, 2.0, 3.0],
            "Low": [1.0, 2.0, 2.0, 3.0],
            "Close": [1.0, 2.0, 2.5, 3.0],
            "Volume": [10, 20, 25, 30],
        }
    )


def test_missing_summary_counts_gaps():
    df = make_df()
    df.loc[1, "Close"] = np.nan
    summary = missing_summary(df)
    assert summary["Close"] == 1
    assert summary["Open"] == 0


def test_find_duplicate_dates_returns_both_rows():
    dups = find_duplicate_dates(make_df())
    assert len(dups) == 2
    assert (dups["Date"] == pd.Timestamp("2020-01-02")).all()


def test_fill_missing_forward():
    df = pd.DataFrame({"Close": [1.0, np.nan, 3.0], "Open": [1.0, 2.0, 3.0]})
    out = fill_missing(df, method="ffill")
    assert out["Close"].tolist() == [1.0, 1.0, 3.0]


def test_fill_missing_with_number():
    df = pd.DataFrame({"Close": [1.0, np.nan, 3.0]})
    out = fill_missing(df, method=0.0)
    assert out["Close"].tolist() == [1.0, 0.0, 3.0]


def test_remove_invalid_rows_drops_bad_prices_and_volume():
    df = pd.DataFrame(
        {
            "Date": pd.to_datetime(["2020-01-01", "2020-01-02", "2020-01-03"]),
            "Open": [1.0, 0.0, 3.0],        # middle row Open = 0 -> invalid
            "High": [1.0, 2.0, 3.0],
            "Low": [1.0, 2.0, 3.0],
            "Close": [1.0, np.nan, 3.0],    # middle row Close = NaN -> invalid
            "Volume": [10, -5, 30],         # middle row Volume < 0 -> invalid
        }
    )
    out = remove_invalid_rows(df)
    # Only the middle row is bad; first and last rows are valid.
    assert len(out) == 2
    assert out["Date"].tolist() == [
        pd.Timestamp("2020-01-01"),
        pd.Timestamp("2020-01-03"),
    ]


def test_clean_data_sorts_and_removes_duplicates():
    out = clean_data(make_df())
    assert len(out) == 3
    assert out["Date"].is_monotonic_increasing
    # Duplicate 2020-01-02 -> keep last (Close 2.5).
    row = out[out["Date"] == pd.Timestamp("2020-01-02")].iloc[0]
    assert row["Close"] == pytest.approx(2.5)
    assert list(out.index) == [0, 1, 2]


def test_filter_date_range_inclusive():
    out = filter_date_range(make_df(), start="2020-01-02", end="2020-01-03")
    assert out["Date"].min() == pd.Timestamp("2020-01-02")
    assert out["Date"].max() == pd.Timestamp("2020-01-03")


def test_cleaning_report_keys_and_counts():
    before = make_df()
    after = clean_data(before)
    report = cleaning_report(before, after)
    assert report["rows_before"] == 4
    assert report["rows_after"] == 3
    assert report["rows_removed"] == 1
    assert report["duplicates_before"] == 1
    assert report["duplicates_after"] == 0
