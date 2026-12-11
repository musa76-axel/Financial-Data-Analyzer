"""Unit tests for src/statistics_engine.py (Member 1)."""

import pandas as pd
import pytest

from src.statistics_engine import (
    correlation,
    correlation_matrix,
    covariance,
    covariance_matrix,
    descriptive_statistics,
    linear_regression,
    mean,
    median,
    standard_deviation,
    variance,
)


def test_mean_median():
    data = [1, 2, 3, 4]
    assert mean(data) == pytest.approx(2.5)
    assert median(data) == pytest.approx(2.5)


def test_variance_and_std_sample():
    data = [1, 2, 3, 4]
    # Sample variance (ddof=1) of 1..4 is 5/3 ≈ 1.6667; std ≈ 1.2910.
    assert variance(data) == pytest.approx(5 / 3)
    assert standard_deviation(data) == pytest.approx((5 / 3) ** 0.5)


def test_mean_ignores_missing_values():
    assert mean([1, 2, None, 4]) == pytest.approx(7 / 3)


def test_correlation_perfect_positive():
    assert correlation([1, 2, 3], [2, 4, 6]) == pytest.approx(1.0)


def test_covariance_value():
    # cov([1,2,3], [2,4,6]) with ddof=1 == 2.0
    assert covariance([1, 2, 3], [2, 4, 6]) == pytest.approx(2.0)


def test_linear_regression_exact_line():
    result = linear_regression([1, 2, 3, 4], [5, 7, 9, 11])  # y = 2x + 3
    assert result["slope"] == pytest.approx(2.0)
    assert result["intercept"] == pytest.approx(3.0)
    assert result["r_squared"] == pytest.approx(1.0)
    assert result["n"] == 4


def test_correlation_matrix_shape():
    df = pd.DataFrame({"a": [1, 2, 3], "b": [2, 4, 6], "c": ["x", "y", "z"]})
    corr = correlation_matrix(df)
    assert list(corr.columns) == ["a", "b"]  # non-numeric column ignored


def test_covariance_matrix_shape():
    df = pd.DataFrame({"a": [1, 2, 3], "b": [2, 4, 6]})
    cov = covariance_matrix(df)
    assert cov.shape == (2, 2)


def test_descriptive_statistics_series():
    stats = descriptive_statistics([1, 2, 3, 4])
    assert stats["count"] == 4
    assert stats["mean"] == pytest.approx(2.5)
    assert stats["median"] == pytest.approx(2.5)


def test_descriptive_statistics_dataframe():
    df = pd.DataFrame({"a": [1, 2, 3, 4], "b": [10, 20, 30, 40]})
    stats = descriptive_statistics(df)
    assert stats.shape == (2, 7)  # 2 columns x 7 statistics
    assert stats.loc["a", "mean"] == pytest.approx(2.5)
