"""usage: python cli.py prices.csv my_features.py   (file defines features(df))"""
import importlib.util
import sys

import pandas as pd

from leakcheck import check

if len(sys.argv) != 3:
    sys.exit(__doc__)
df = pd.read_csv(sys.argv[1], index_col=0, parse_dates=True)
spec = importlib.util.spec_from_file_location("user_features", sys.argv[2])
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
report = check(df, module.features)[0]
print(report.to_string(index=False))
sys.exit(int(report.leaked.any()))
