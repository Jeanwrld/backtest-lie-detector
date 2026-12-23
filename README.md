# Is your backtest lying?

A backtest that peeks at the future looks brilliant and fails live. This tool
reruns your feature code on truncated history and flags past values that change.

## Run

    pip install -r requirements.txt
    python test_leakcheck.py
    streamlit run app.py

Check your own code locally (exit code 1 means a leak, so it works in CI):

    python cli.py prices.csv my_features.py

## What it cannot catch

Revised or survivorship-biased data, leaks in labels or model training done
outside the function, and data the function loads by itself.

## Credits

Built for GenHacks with help from Claude (code and idea) and ChatGPT
(brainstorming). The truncation test is an established technique, also used by
Peek and nullcheck.
