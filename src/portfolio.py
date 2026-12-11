"""portfolio.py
=============
Portfolio tracking for FinScope (Member 2).

Values a set of holdings against the latest market prices, and reports
cost, market value, profit/loss, return and asset allocation.

A "holdings" DataFrame needs columns:
    Ticker, Quantity, Purchase_Price   (Purchase_Date optional)

Public API
----------
load_portfolio(filepath)                       -> DataFrame
latest_close(prices)                           -> float
latest_prices_from_dir(price_dir, tickers)     -> dict {ticker: price}
value_portfolio(holdings, latest_prices)       -> DataFrame
portfolio_summary(holdings, latest_prices)     -> dict
asset_allocation(holdings, latest_prices)      -> DataFrame

Prices are in whatever unit you pass (JSE CSVs are in cents). Money figures
are therefore in the same unit; divide by 100 to show Rand if needed.
"""

from __future__ import annotations

import os

import pandas as pd

REQUIRED_HOLDING_COLUMNS = ["Ticker", "Quantity", "Purchase_Price"]

# Accept common header spellings and standardise them.
_COLUMN_ALIASES = {
    "ticker": "Ticker",
    "symbol": "Ticker",
    "quantity": "Quantity",
    "qty": "Quantity",
    "shares": "Quantity",
    "purchase_date": "Purchase_Date",
    "buy_date": "Purchase_Date",
    "purchase_price": "Purchase_Price",
    "buy_price": "Purchase_Price",
    "cost_price": "Purchase_Price",
    "price": "Purchase_Price",
}


def load_portfolio(filepath: str) -> pd.DataFrame:
    """Load and validate a holdings CSV, returning a tidy DataFrame."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"File not found: {filepath}")

    df = pd.read_csv(filepath)
    df.columns = [str(c).strip() for c in df.columns]
    df = df.rename(
        columns={c: _COLUMN_ALIASES[c.lower()] for c in df.columns if c.lower() in _COLUMN_ALIASES}
    )

    missing = [c for c in REQUIRED_HOLDING_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Portfolio is missing required column(s): {missing}. "
            f"Expected at least {REQUIRED_HOLDING_COLUMNS}."
        )

    df["Ticker"] = df["Ticker"].astype(str).str.strip().str.upper()
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["Purchase_Price"] = pd.to_numeric(df["Purchase_Price"], errors="coerce")
    if "Purchase_Date" in df.columns:
        df["Purchase_Date"] = pd.to_datetime(df["Purchase_Date"], errors="coerce")

    return df.reset_index(drop=True)


def latest_close(prices) -> float:
    """Last valid Close price from a Series or a DataFrame with 'Close'."""
    if isinstance(prices, pd.DataFrame):
        prices = prices["Close"]
    series = pd.Series(prices).astype("float64").dropna()
    if series.empty:
        raise ValueError("Price series is empty.")
    return float(series.iloc[-1])


def latest_prices_from_dir(price_dir: str, tickers=None) -> dict:
    """Build {ticker: latest close} by reading every CSV in ``price_dir``.

    File name is the ticker (e.g. ``CPI.csv`` -> ``{"CPI": last_close}``).
    If ``tickers`` is given, only those are returned.
    """
    wanted = {str(t).upper() for t in tickers} if tickers is not None else None
    result: dict = {}
    for name in os.listdir(price_dir):
        if not name.lower().endswith(".csv"):
            continue
        ticker = os.path.splitext(name)[0].upper()
        if wanted is not None and ticker not in wanted:
            continue
        path = os.path.join(price_dir, name)
        try:
            result[ticker] = latest_close(pd.read_csv(path))
        except (KeyError, ValueError):
            continue
    return result


def value_portfolio(holdings: pd.DataFrame, latest_prices: dict) -> pd.DataFrame:
    """Return holdings with Cost, Market_Value, Profit_Loss and Return_Pct."""
    df = holdings.copy()
    df["Ticker"] = df["Ticker"].astype(str).str.upper()
    df["Current_Price"] = df["Ticker"].map(latest_prices)

    df["Cost"] = df["Quantity"] * df["Purchase_Price"]
    df["Market_Value"] = df["Quantity"] * df["Current_Price"]
    df["Profit_Loss"] = df["Market_Value"] - df["Cost"]
    df["Return_Pct"] = df["Profit_Loss"] / df["Cost"]
    return df


def portfolio_summary(holdings: pd.DataFrame, latest_prices: dict) -> dict:
    """Aggregate the portfolio into total cost, value, profit/loss and return."""
    valued = value_portfolio(holdings, latest_prices)
    total_cost = float(valued["Cost"].sum())
    total_value = float(valued["Market_Value"].sum())
    total_pl = float(valued["Profit_Loss"].sum())
    total_return = total_pl / total_cost if total_cost else float("nan")
    return {
        "total_cost": total_cost,
        "total_value": total_value,
        "total_profit_loss": total_pl,
        "total_return_pct": total_return,
    }


def asset_allocation(holdings: pd.DataFrame, latest_prices: dict) -> pd.DataFrame:
    """Return each holding's market value and portfolio weight (0-1)."""
    valued = value_portfolio(holdings, latest_prices)
    total = float(valued["Market_Value"].sum())
    alloc = valued[["Ticker", "Market_Value"]].copy()
    alloc["Weight"] = alloc["Market_Value"] / total if total else float("nan")
    return alloc.reset_index(drop=True)
