"""Unit tests for src/performance.py (Member 2)."""

import pandas as pd
import pytest

from src.performance import (
    annualised_return,
    cagr,
    compare_to_benchmark,
    cumulative_growth,
    cumulative_returns,
    daily_returns,
    growth_of_100,
    total_return,
)


def test_daily_returns_values():
    prices = [100, 110, 121]
    r = daily_returns(prices)
    assert len(r) == 2
    assert r.iloc[0] == pytest.approx(0.10)
    assert r.iloc[1] == pytest.approx(0.10)


def test_total_return():
    assert total_return([100, 110, 121]) == pytest.approx(0.21)


def test_cumulative_returns():
    cr = cumulative_returns([100, 110, 121])
    assert cr.iloc[0] == pytest.approx(0.0)
    assert cr.iloc[-1] == pytest.approx(0.21)


def test_cumulative_growth_and_growth_of_100():
    cg = cumulative_growth([100, 110, 121])
    assert cg.iloc[0] == pytest.approx(1.0)
    assert cg.iloc[-1] == pytest.approx(1.21)

    g100 = growth_of_100([100, 110, 121])
    assert g100.iloc[0] == pytest.approx(100.0)
    assert g100.iloc[-1] == pytest.approx(121.0)


def test_annualised_return_arithmetic():
    # Two +10% days -> mean daily 0.10 -> *252
    assert annualised_return([100, 110, 121]) == pytest.approx(0.10 * 252)


def test_cagr_explicit_years():
    # 100 -> 121 over 2 years = 10% CAGR
    assert cagr(pd.Series([100, 121]), years=2.0) == pytest.approx(0.10)


def test_cagr_uses_datetime_index():
    prices = pd.Series(
        [100.0, 121.0],
        index=pd.to_datetime(["2020-01-01", "2022-01-01"]),
    )
    # ~2 years -> close to 10%
    assert cagr(prices) == pytest.approx(0.10, abs=0.01)


def test_accepts_dataframe_with_close_column():
    df = pd.DataFrame({"Date": [1, 2, 3], "Close": [100.0, 110.0, 121.0]})
    assert total_return(df) == pytest.approx(0.21)


def test_compare_to_benchmark_excess_return():
    asset = [100, 110]      # +10%
    bench = [100, 105]      # +5%
    result = compare_to_benchmark(asset, bench)
    assert result["asset_total_return"] == pytest.approx(0.10)
    assert result["benchmark_total_return"] == pytest.approx(0.05)
    assert result["excess_total_return"] == pytest.approx(0.05)
