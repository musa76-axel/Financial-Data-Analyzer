"""statistics_engine.py
=====================
General statistical analysis for FinScope (Member 1).

Provides the descriptive statistics and relationship measures used across
the app: mean, median, variance, standard deviation, correlation,
covariance and simple linear regression.

Public API
----------
mean(data) / median(data) / variance(data) / standard_deviation(data)
descriptive_statistics(data)   -> Series (for a column) or DataFrame (many)
correlation(x, y)              -> float
covariance(x, y)               -> float
correlation_matrix(df)         -> DataFrame
covariance_matrix(df)          -> DataFrame
linear_regression(x, y)        -> dict(slope, intercept, r_squared, n)
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def _clean_series(data) -> pd.Series:
    """Turn input into a float Series with missing values removed."""
    return pd.Series(data, dtype="float64").dropna().reset_index(drop=True)


def mean(data) -> float:
    return float(_clean_series(data).mean())


def median(data) -> float:
    return float(_clean_series(data).median())


def variance(data, ddof: int = 1) -> float:
    """Sample variance (ddof=1 by default)."""
    return float(_clean_series(data).var(ddof=ddof))


def standard_deviation(data, ddof: int = 1) -> float:
    """Sample standard deviation (ddof=1 by default)."""
    return float(_clean_series(data).std(ddof=ddof))


def descriptive_statistics(data):
    """Summarise one column (returns a Series) or many (returns a DataFrame).

    Statistics: count, mean, median, variance, std, min, max.
    """
    stats = ["count", "mean", "median", "variance", "std", "min", "max"]

    if isinstance(data, pd.DataFrame):
        num = data.select_dtypes("number")
        out = pd.DataFrame(
            {
                "count": num.count(),
                "mean": num.mean(),
                "median": num.median(),
                "variance": num.var(ddof=1),
                "std": num.std(ddof=1),
                "min": num.min(),
                "max": num.max(),
            }
        )
        return out[stats]

    s = _clean_series(data)
    return pd.Series(
        {
            "count": s.count(),
            "mean": s.mean(),
            "median": s.median(),
            "variance": s.var(ddof=1),
            "std": s.std(ddof=1),
            "min": s.min(),
            "max": s.max(),
        }
    )


def _paired(x, y) -> pd.DataFrame:
    """Align two equal-length inputs into a two-column frame, dropping NaNs."""
    xa = np.asarray(x, dtype="float64")
    ya = np.asarray(y, dtype="float64")
    if xa.shape != ya.shape:
        raise ValueError("x and y must have the same length.")
    return pd.DataFrame({"x": xa, "y": ya}).dropna()


def covariance(x, y, ddof: int = 1) -> float:
    """Sample covariance between two variables."""
    d = _paired(x, y)
    return float(d["x"].cov(d["y"]))


def correlation(x, y, method: str = "pearson") -> float:
    """Correlation coefficient between two variables."""
    d = _paired(x, y)
    return float(d["x"].corr(d["y"], method=method))


def correlation_matrix(df: pd.DataFrame, method: str = "pearson") -> pd.DataFrame:
    """Correlation matrix across all numeric columns."""
    return df.select_dtypes("number").corr(method=method)


def covariance_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Covariance matrix across all numeric columns."""
    return df.select_dtypes("number").cov()


def linear_regression(x, y) -> dict:
    """Fit ``y = slope * x + intercept`` by ordinary least squares.

    Returns a dict with slope, intercept, r_squared and the number of points.
    """
    d = _paired(x, y)
    if len(d) < 2:
        raise ValueError("Need at least two paired observations for regression.")

    xa = d["x"].to_numpy()
    ya = d["y"].to_numpy()
    slope, intercept = np.polyfit(xa, ya, 1)

    y_hat = slope * xa + intercept
    ss_res = float(((ya - y_hat) ** 2).sum())
    ss_tot = float(((ya - ya.mean()) ** 2).sum())
    r_squared = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0

    return {
        "slope": float(slope),
        "intercept": float(intercept),
        "r_squared": float(r_squared),
        "n": int(len(d)),
    }
