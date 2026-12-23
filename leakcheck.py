"""Find look-ahead bias by replaying feature code on truncated history."""
import numpy as np
import pandas as pd


def _run(fn, df):
    out = fn(df.copy())
    if isinstance(out, pd.Series):
        out = out.to_frame(out.name or "signal")
    if not isinstance(out, pd.DataFrame) or not out.index.equals(df.index):
        raise ValueError("Return a Series or DataFrame with the same index as the input.")
    return out


def _differs(a, b):
    """True where two columns disagree. NaN equals NaN."""
    if pd.api.types.is_numeric_dtype(a) and pd.api.types.is_numeric_dtype(b):
        x = a.to_numpy(float, na_value=np.nan)
        y = b.to_numpy(float, na_value=np.nan)
        return ~np.isclose(x, y, rtol=1e-8, atol=1e-9, equal_nan=True)
    same = (a.to_numpy() == b.to_numpy()) | (a.isna().to_numpy() & b.isna().to_numpy())
    return ~same


def check(df, fn, warmup=30):
    """Return (report, full-history output, day-by-day replayed output)."""
    if not (df.index.is_unique and df.index.is_monotonic_increasing):
        raise ValueError("Dates must be unique and sorted oldest first.")
    if len(df) < warmup:
        raise ValueError(f"Need at least {warmup} rows.")

    full = _run(fn, df)
    again = _run(fn, df)
    if any(_differs(full[c], again[c]).any() for c in full):
        raise ValueError("Results differ between identical runs. Fix the random seed.")

    changed = {c: np.zeros(len(df), dtype=bool) for c in full}
    latest = []
    for end in range(warmup, len(df) + 1):
        part = _run(fn, df.iloc[:end]).reindex(columns=full.columns)
        latest.append(part.iloc[[-1]])
        for c in full:
            changed[c][:end] |= _differs(full[c].iloc[:end], part[c])

    replay = pd.concat(latest).reindex(df.index)
    report = pd.DataFrame(
        {
            "column": c,
            "leaked": bool(hit.any()),
            "rows_changed": int(hit.sum()),
            "first_changed": str(df.index[hit.argmax()]) if hit.any() else "",
        }
        for c, hit in changed.items()
    )
    return report, full, replay


def equity(close, signal, start):
    """Growth of 1 unit: long if signal > 0, short if < 0. No fees."""
    position = np.sign(pd.to_numeric(signal, errors="coerce").astype(float)).fillna(0)
    position.iloc[:start] = 0
    next_return = close.pct_change().shift(-1).fillna(0)
    return (1 + position * next_return).cumprod()
