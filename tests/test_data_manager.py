"""Unit tests for src/data_manager.py (Member 1).

Run from the project root with:
    pytest -q
"""

import pandas as pd
import pytest

from src.data_manager import (
    REQUIRED_COLUMNS,
    DataValidationError,
    load_csv,
    load_data,
    load_excel,
    validate_data,
)

SAMPLE_CSV = """Date,Open,High,Low,Close,Volume
2020-01-03,10.0,11.0,9.5,10.5,1000
2020-01-02,9.0,10.0,8.5,9.5,900
2020-01-02,9.1,10.1,8.6,9.6,950
2020-01-04,10.5,11.5,10.0,11.0,1100
"""


def _write_sample(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text(SAMPLE_CSV, encoding="utf-8")
    return path


def test_load_csv_returns_clean_sorted_frame(tmp_path):
    df = load_csv(_write_sample(tmp_path))

    # Exact contract columns, in order.
    assert list(df.columns) == REQUIRED_COLUMNS
    # Correct dtypes.
    assert pd.api.types.is_datetime64_any_dtype(df["Date"])
    assert pd.api.types.is_numeric_dtype(df["Close"])
    assert pd.api.types.is_numeric_dtype(df["Volume"])
    # Sorted oldest -> newest.
    assert df["Date"].is_monotonic_increasing
    # Duplicate date collapsed: 4 input rows -> 3 unique dates.
    assert len(df) == 3
    assert df["Date"].dt.strftime("%Y-%m-%d").tolist() == [
        "2020-01-02",
        "2020-01-03",
        "2020-01-04",
    ]


def test_duplicate_date_keeps_last_entry(tmp_path):
    df = load_csv(_write_sample(tmp_path))
    row = df[df["Date"] == pd.Timestamp("2020-01-02")].iloc[0]
    # The second 2020-01-02 row (Close=9.6) should win.
    assert row["Close"] == pytest.approx(9.6)


def test_missing_required_column_raises(tmp_path):
    path = tmp_path / "missing.csv"
    path.write_text("Date,Open,Close,Volume\n2020-01-02,1,2,3\n", encoding="utf-8")
    with pytest.raises(DataValidationError):
        load_csv(path)


def test_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load_csv("this_file_does_not_exist.csv")


def test_load_excel(tmp_path):
    path = tmp_path / "sample.xlsx"
    pd.DataFrame(
        {
            "Date": ["2020-01-02", "2020-01-03"],
            "Open": [1.0, 2.0],
            "High": [1.0, 2.0],
            "Low": [1.0, 2.0],
            "Close": [1.5, 2.5],
            "Volume": [10, 20],
        }
    ).to_excel(path, index=False)

    df = load_excel(path)
    assert len(df) == 2
    assert pd.api.types.is_datetime64_any_dtype(df["Date"])
    assert pd.api.types.is_numeric_dtype(df["Close"])


def test_load_data_dispatches_csv(tmp_path):
    df = load_data(_write_sample(tmp_path))
    assert not df.empty


def test_load_data_rejects_unsupported_type(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("hello", encoding="utf-8")
    with pytest.raises(ValueError):
        load_data(path)


def test_validate_data_report(tmp_path):
    df = load_csv(_write_sample(tmp_path))
    report = validate_data(df)

    assert report["rows"] == 3
    assert report["duplicate_dates"] == 0
    assert report["missing_required"] == []
    assert report["non_numeric"] == []
    assert report["date_min"] == "2020-01-02"
    assert report["date_max"] == "2020-01-04"
