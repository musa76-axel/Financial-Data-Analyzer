"""performance.py
================
Investment performance calculations for FinScope (Member 2).

Works on a single price series (or a DataFrame with a 'Close' column).

Public API
----------
daily_returns(data)                  -> Series of simple daily returns
cumulative_returns(data)             -> Series of cumulative return from start
cumulative_growth(data)              -> Series of growth factor (start = 1.0)
growth_of_100(data)                  -> Series normalised so start = 100
total_return(data)                   -> float
annualised_return(data, ppy=252)     -> float (arithmetic, mean daily * ppy)
cagr(data, years=None, ppy=252)      -> float (compound annual growth rate)
compare_to_benchmark(asset, bench)   -> dict
"""

from __future__ import annotations

import pandas as pd


def _to_price_series(data) -> pd.Series:
    """Return a clean price Series from a Series or a DataFrame.

    If a DataFrame has a ``Date`` column, the index is set to those dates so
    time-based measures (e.g. CAGR) use the true calendar period.
    """
    if isinstance(data, pd.DataFrame):
        frame = data
        if "Close" in frame.columns:
            if "Date" in frame.columns:
                frame = frame.copy()
                frame["Date"] = pd.to_datetime(frame["Date"])
                frame = frame.sort_values("Date").set_index("Date")
            series = frame["Close"]
        elif frame.shape[1] == 1:
            series = frame.iloc[:, 0]
        else:
            raise ValueError("Pass a Series or a DataFrame with a 'Close' column.")
    else:
        series = pd.Series(data)

    series = series.astype("float64").dropna()
    if series.empty:
        raise ValueError("Price series is empty.")
    return series


def daily_returns(data) -> pd.Series:
    """Simple daily returns: r_t = P_t / P_(t-1) - 1."""
    prices = _to_price_series(data)
    return prices.pct_change(fill_method=None).dropna()


def cumulative_returns(data) -> pd.Series:
    """Cumulative return at each point relative to the first price."""
    prices = _to_price_series(data)
    return prices / prices.iloc[0] - 1.0


def cumulative_growth(data) -> pd.Series:
    """Growth factor at each point (first price = 1.0)."""
    prices = _to_price_series(data)
    return prices / prices.iloc[0]


def growth_of_100(data) -> pd.Series:
    """Value of 100 invested at the start, at each point in time."""
    prices = _to_price_series(data)
    return prices / prices.iloc[0] * 100.0


def total_return(data) -> float:
    """Total return over the whole period (end / start - 1)."""
    prices = _to_price_series(data)
    return float(prices.iloc[-1] / prices.iloc[0] - 1.0)


def annualised_return(data, periods_per_year: int = 252) -> float:
    """Arithmetic annualised return = mean daily return * periods per year."""
    returns = daily_returns(data)
    return float(returns.mean() * periods_per_year)


def cagr(
    data,
    years: float | None = None,
    periods_per_year: int = 252,
) -> float:
    """Compound Annual Growth Rate.

    If ``years`` is not given it is derived from a DatetimeIndex, otherwise
    from the number of observations and ``periods_per_year``.
    """
    prices = _to_price_series(data)

    if years is None:
        if isinstance(prices.index, pd.DatetimeIndex):
            years = (prices.index[-1] - prices.index[0]).days / 365.25
        else:
            years = (len(prices) - 1) / periods_per_year

    if years <= 0:
        raise ValueError("The period must be longer than zero years.")

    growth = prices.iloc[-1] / prices.iloc[0]
    return float(growth ** (1.0 / years) - 1.0)


def compare_to_benchmark(
    asset,
    benchmark,
    periods_per_year: int = 252,
) -> dict:
    """Compare an asset's performance against a benchmark."""
    a = _to_price_series(asset)
    b = _to_price_series(benchmark)

    asset_total = total_return(a)
    bench_total = total_return(b)

    return {
        "asset_total_return": asset_total,
        "benchmark_total_return": bench_total,
        "excess_total_return": asset_total - bench_total,
        "asset_cagr": cagr(a, periods_per_year=periods_per_year),
        "benchmark_cagr": cagr(b, periods_per_year=periods_per_year),
    }
