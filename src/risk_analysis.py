"""risk_analysis.py
=================
Financial risk measures for FinScope (Member 2).

All functions accept a price Series (or a DataFrame with a 'Close' column)
and return plain floats so they are easy to display on the dashboard.

Public API
----------
volatility(prices, ppy=252)                 -> float (annualised std of returns)
drawdown_series(prices)                     -> Series (drawdown at each point)
max_drawdown(prices)                        -> float (most negative drawdown)
sharpe_ratio(prices, rf=0.0, ppy=252)       -> float
sortino_ratio(prices, rf=0.0, ppy=252)      -> float
value_at_risk(prices, confidence=0.95)      -> float (positive loss fraction)
risk_summary(prices, rf=0.0, ppy=252)       -> dict of the above

Notes
-----
* Returns are simple daily returns from :func:`performance.daily_returns`.
* ``ppy`` = periods per year (252 trading days).
* Value at Risk uses the historical method: the loss you would not exceed on
  ``confidence`` of days (e.g. 0.95 -> the 5th-percentile daily return).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.performance import _to_price_series, daily_returns


def volatility(prices, periods_per_year: int = 252) -> float:
    """Annualised volatility: standard deviation of daily returns * sqrt(ppy)."""
    returns = daily_returns(prices)
    if len(returns) < 2:
        return float("nan")
    return float(returns.std(ddof=1) * np.sqrt(periods_per_year))


def drawdown_series(prices) -> pd.Series:
    """Drawdown at every point: current price / running peak - 1 (<= 0)."""
    p = _to_price_series(prices)
    running_peak = p.cummax()
    return p / running_peak - 1.0


def max_drawdown(prices) -> float:
    """Largest peak-to-trough decline (a negative number, e.g. -0.25 = -25%)."""
    return float(drawdown_series(prices).min())


def sharpe_ratio(
    prices,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    """Annualised Sharpe ratio: excess return per unit of total risk.

    ``risk_free_rate`` is an annual rate (e.g. 0.05 for 5%).
    """
    returns = daily_returns(prices)
    if len(returns) < 2:
        return float("nan")
    rf_daily = risk_free_rate / periods_per_year
    excess = returns - rf_daily
    sd = excess.std(ddof=1)
    if sd == 0:
        return float("nan")
    return float(excess.mean() / sd * np.sqrt(periods_per_year))


def sortino_ratio(
    prices,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> float:
    """Annualised Sortino ratio: excess return per unit of *downside* risk.

    Downside deviation uses only negative excess returns.
    """
    returns = daily_returns(prices)
    if len(returns) < 2:
        return float("nan")
    rf_daily = risk_free_rate / periods_per_year
    excess = returns - rf_daily
    downside = excess.clip(upper=0)
    downside_dev = float(np.sqrt((downside**2).mean()))
    if downside_dev == 0:
        return float("nan")
    return float(excess.mean() / downside_dev * np.sqrt(periods_per_year))


def value_at_risk(prices, confidence: float = 0.95) -> float:
    """Historical 1-day Value at Risk, returned as a *positive* loss fraction.

    Example: 0.036 means "on a bad day (5% of the time) you could lose 3.6%".
    """
    if not 0.0 < confidence < 1.0:
        raise ValueError("confidence must be between 0 and 1 (e.g. 0.95).")
    returns = daily_returns(prices)
    if returns.empty:
        return float("nan")
    alpha = (1.0 - confidence) * 100.0
    return float(-np.percentile(returns, alpha))


def risk_summary(
    prices,
    risk_free_rate: float = 0.0,
    periods_per_year: int = 252,
) -> dict:
    """Return every key risk measure in one dictionary (dashboard-friendly)."""
    return {
        "volatility": volatility(prices, periods_per_year),
        "max_drawdown": max_drawdown(prices),
        "sharpe_ratio": sharpe_ratio(prices, risk_free_rate, periods_per_year),
        "sortino_ratio": sortino_ratio(prices, risk_free_rate, periods_per_year),
        "var_95": value_at_risk(prices, 0.95),
    }
