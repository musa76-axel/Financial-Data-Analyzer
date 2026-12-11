"""Unit tests for src/portfolio.py (Member 2)."""

import pandas as pd
import pytest

from src.portfolio import (
    asset_allocation,
    latest_close,
    latest_prices_from_dir,
    load_portfolio,
    portfolio_summary,
    value_portfolio,
)


def make_holdings():
    return pd.DataFrame(
        {
            "Ticker": ["A", "B"],
            "Quantity": [10, 5],
            "Purchase_Price": [100.0, 200.0],
        }
    )


def test_value_portfolio_columns_and_math():
    valued = value_portfolio(make_holdings(), {"A": 120.0, "B": 180.0})
    a = valued.iloc[0]
    b = valued.iloc[1]

    assert a["Cost"] == pytest.approx(1000.0)
    assert a["Market_Value"] == pytest.approx(1200.0)
    assert a["Profit_Loss"] == pytest.approx(200.0)
    assert a["Return_Pct"] == pytest.approx(0.20)

    assert b["Cost"] == pytest.approx(1000.0)
    assert b["Market_Value"] == pytest.approx(900.0)
    assert b["Profit_Loss"] == pytest.approx(-100.0)
    assert b["Return_Pct"] == pytest.approx(-0.10)


def test_portfolio_summary_totals():
    summary = portfolio_summary(make_holdings(), {"A": 120.0, "B": 180.0})
    assert summary["total_cost"] == pytest.approx(2000.0)
    assert summary["total_value"] == pytest.approx(2100.0)
    assert summary["total_profit_loss"] == pytest.approx(100.0)
    assert summary["total_return_pct"] == pytest.approx(0.05)


def test_asset_allocation_weights_sum_to_one():
    alloc = asset_allocation(make_holdings(), {"A": 120.0, "B": 180.0})
    assert alloc["Weight"].sum() == pytest.approx(1.0)
    assert alloc.loc[alloc["Ticker"] == "A", "Weight"].iloc[0] == pytest.approx(1200 / 2100)


def test_load_portfolio_reads_and_standardises_columns(tmp_path):
    path = tmp_path / "portfolio.csv"
    path.write_text(
        "ticker,quantity,purchase_price\nA,10,100\nB,5,200\n", encoding="utf-8"
    )
    df = load_portfolio(path)
    assert list(df.columns) >= ["Ticker", "Quantity", "Purchase_Price"]
    assert df["Quantity"].dtype.kind in "if"
    assert df["Ticker"].tolist() == ["A", "B"]


def test_load_portfolio_missing_column_raises(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("Ticker,Quantity\nA,10\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_portfolio(path)


def test_latest_close_from_dataframe_and_series():
    df = pd.DataFrame({"Close": [100.0, 110.0, 121.0]})
    assert latest_close(df) == pytest.approx(121.0)
    assert latest_close(pd.Series([1.0, 2.0, 3.0])) == pytest.approx(3.0)


def test_latest_prices_from_dir(tmp_path):
    (tmp_path / "A.csv").write_text("Date,Close\n2020-01-01,100\n2020-01-02,110\n", encoding="utf-8")
    (tmp_path / "B.csv").write_text("Date,Close\n2020-01-01,50\n2020-01-02,49\n", encoding="utf-8")

    prices = latest_prices_from_dir(tmp_path)
    assert prices == {"A": pytest.approx(110.0), "B": pytest.approx(49.0)}

    only_a = latest_prices_from_dir(tmp_path, tickers=["A"])
    assert set(only_a) == {"A"}
