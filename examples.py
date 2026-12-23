import numpy as np
import pandas as pd


def centered_average(df):
    """Leaky: center=True averages in the next 3 days."""
    average = df.close.rolling(7, center=True, min_periods=1).mean()
    return (average - df.close).rename("signal")


def full_sample_zscore(df):
    """Leaky: the mean and std include future prices."""
    return ((df.close.mean() - df.close) / df.close.std()).rename("signal")


def tomorrow_peek(df):
    """Leaky: shift(-1) reads tomorrow's close."""
    return (df.close.shift(-1) - df.close).rename("signal")


def momentum(df):
    """Honest: 10-day momentum from past prices only."""
    return df.close.pct_change(10).rename("signal")


def random_walk(n=500, seed=7):
    steps = np.random.default_rng(seed).normal(0, 0.01, n)
    return pd.DataFrame(
        {"close": 100 * np.exp(np.cumsum(steps))},
        index=pd.date_range("2024-01-01", periods=n),
    )
