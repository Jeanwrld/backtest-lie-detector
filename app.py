import inspect

import pandas as pd
import streamlit as st

import examples
from leakcheck import check, equity

WARMUP = 30
CASES = {
    "Centered moving average": examples.centered_average,
    "Full-history z-score": examples.full_sample_zscore,
    "Peeking at tomorrow": examples.tomorrow_peek,
    "Plain momentum": examples.momentum,
}

st.set_page_config(page_title="Is your backtest lying?", layout="wide")
st.html("<style>.block-container {padding-top: 3rem;}</style>")
st.title("Is your backtest lying?")
st.write(
    "We replay a strategy one day at a time with the future hidden. "
    "If a past signal comes out differently, the code was peeking."
)

left, right = st.columns([1, 2], gap="large")
with left:
    fn = CASES[st.radio("Pick a strategy", list(CASES))]
    st.code(inspect.getsource(fn), language="python", wrap_lines=True)
    upload = st.file_uploader("Try your own prices (CSV with date and close)", type="csv")

try:
    if upload:
        df = pd.read_csv(upload)
        df.index = pd.to_datetime(df.pop("date"))
        df = df.sort_index().tail(1000)
    else:
        df = examples.random_walk()
    report, full, replay = check(df, fn, WARMUP)
except (ValueError, KeyError, AttributeError) as error:
    st.error(f"Couldn't read that data. It needs date and close columns. Details: {error}")
    st.stop()

claimed = equity(df.close, full["signal"], WARMUP - 1)
honest = equity(df.close, replay["signal"], WARMUP - 1)

with right:
    if report.leaked.any():
        st.error(f"Lying. {report.rows_changed.max()} past signals changed once the future was hidden.")
    else:
        st.success("No look-ahead found on this data.")
    a, b = st.columns(2)
    a.metric("Backtest claims", f"{claimed.iloc[-1] - 1:+.1%}")
    b.metric("Replayed day by day", f"{honest.iloc[-1] - 1:+.1%}")
    st.line_chart(
        pd.DataFrame({"Backtest claims": claimed, "Replayed": honest}),
        color=["#e8590c", "#1c7ed6"],
        height=320,
        y_label="Value of 1 invested",
    )
    st.dataframe(report, hide_index=True)
    if not upload:
        st.caption("These prices are a random walk, so there is nothing real to predict.")
    st.caption("Returns ignore fees and slippage.")
