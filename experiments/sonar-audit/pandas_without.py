"""companion-stop/recount.py reads clall.txt with pandas, past the filter of without.py. Here the exposed tags are taken out of the table itself.

pandas_without.py program.py [its arguments]"""
import runpy
import sys
from pathlib import Path

import pandas as pd

EXPOSED = set((Path(__file__).resolve().parent / "exposed.txt").read_text().split())
real = pd.read_csv


def read_csv(*a, **k):
    t = real(*a, **k)
    if "tag" not in t:
        return t
    out = t["tag"].isin(EXPOSED)
    print(f"[pandas_without.py left out {t.loc[out, 'tag'].nunique()} of {len(EXPOSED)} exposed tags]", file=sys.stderr)
    return t[~out].reset_index(drop=True)


if __name__ == "__main__":
    pd.read_csv = read_csv
    sys.argv = sys.argv[1:]
    runpy.run_path(sys.argv[0], run_name="__main__")
