"""List the rows behind "rows of a changed code disagree with the rows of its old code".

Prints only the conflicting (code, date) rows of the four raw file kinds: no prices of other stocks, no outcomes.

  python diagnose_code_conflict.py <raw dir> [<raw dir> ...]
"""
import glob
import os
import sys

import pandas as pd

from limitup_pilot import ALIASES

pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200)
for raw in sys.argv[1:]:
    for kind in ("daily", "stk_limit", "limit_list_d", "stock_st"):
        n_files = n_conf = 0
        for path in sorted(glob.glob(os.path.join(raw, kind, "*.csv.gz"))):
            df = pd.read_csv(path, dtype=str)
            if "trade_date" not in df.columns:
                continue
            n_files += 1
            df["orig_code"] = df["ts_code"]
            df["ts_code"] = df["ts_code"].replace(ALIASES)
            cols = [c for c in df.columns if c != "orig_code"]
            d = df[df.duplicated(["ts_code", "trade_date"], keep=False)]
            if kind == "stock_st" or d.empty:
                continue
            n = d.drop_duplicates(cols).groupby(["ts_code", "trade_date"]).size()
            bad = n[n > 1].index
            if len(bad):
                n_conf += len(bad)
                rows = d[pd.MultiIndex.from_frame(d[["ts_code", "trade_date"]]).isin(bad)]
                differing = [c for c in cols if rows.groupby(["ts_code", "trade_date"])[c].nunique(dropna=False).max() > 1]
                print("\n%s %s: %d conflicting (code, date); differing columns: %s" % (kind, os.path.basename(path), len(bad), differing))
                print(rows[["orig_code", "ts_code", "trade_date"] + differing].to_string(index=False))
        print("%s / %s: %d files, %d conflicting (code, date) pairs" % (raw, kind, n_files, n_conf))
print("\nknown renames:", ALIASES)
