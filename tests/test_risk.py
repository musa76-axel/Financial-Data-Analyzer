"""Unit tests for src/risk_analysis.py (Member 2)."""

import numpy as np
import pandas as pd
import pytest

from src.risk_analysis import (
    drawdown_series,
    max_drawdown,
    risk_summary,
    sharpe_ratio,
    sortino_ratio,
    value_at_risk,
    volatility,
)

# A small price path built from known daily returns.
RETURNS = np.array([0.01, -0.01, 0.02])
PRICES = 100.0 * np.cumprod(np.concatenate([[1.0], 1.0 + RETURNS]))


def test_volatility_matches_formula():
    expected = RETURNS.std(ddof=1) * np.sqrt(252)
    assert volatility(PRICES) == pytest.approx(expected)


def test_drawdown_series_values():
    prices = pd.Series([100.0, 120.0, 90.0, 110.0])
    dd = drawdown_series(prices)
    assert dd.iloc[0] == pytest.approx(0.0)      # at the peak
    assert dd.iloc[2] == pytest.approx(-0.25)    # 90/120 - 1
    assert dd.max() == pytest.approx(0.0)


def test_max_drawdown():
    prices = pd.Series([100.0, 120.0, 90.0, 110.0])
    assert max_drawdown(prices) == pytest.approx(-0.25)


def test_sharpe_ratio_matches_formula():
    expected = RETURNS.mean() / RETURNS.std(ddof=1) * np.sqrt(252)
    assert sharpe_ratio(PRICES, risk_free_rate=0.0) == pytest.approx(expected)


def test_sortino_ratio_matches_formula():
    downside = np.where(RETURNS < 0, RETURNS, 0.0)
    downside_dev = np.sqrt((downside**2).mean())
    expected = RETURNS.mean() / downside_dev * np.sqrt(252)
    assert sortino_ratio(PRICES, risk_free_rate=0.0) == pytest.approx(expected)


def test_sortino_nan_when_no_downside():
    up_only = pd.Series([100.0, 101.0, 102.0, 103.0])
    assert np.isnan(sortino_ratio(up_only))


def test_value_at_risk_positive_and_correct():
    expected = -np.percentile(RETURNS, 5)
    var = value_at_risk(PRICES, confidence=0.95)
    assert var == pytest.approx(expected)
    assert var > 0  # expressed as a positive loss


def test_value_at_risk_rejects_bad_confidence():
    with pytest.raises(ValueError):
        value_at_risk(PRICES, confidence=1.5)


def test_risk_summary_keys():
    summary = risk_summary(PRICES)
    assert set(summary) == {
        "volatility",
        "max_drawdown",
        "sharpe_ratio",
        "sortino_ratio",
        "var_95",
    }
