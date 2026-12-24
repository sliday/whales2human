"""The check with the call type held, on calls that have both distances. Asked for in review.

Usage: python3 -I experiments/near-strangers/same_calls.py S02.csv
In after.py the distance to the own clan and that to the others were averaged over different calls, because a type
needs 10 usable calls in a clan. Here a call counts only if it has a distance to its own clan and to another one.
"""
import contextlib
import io
import pathlib
import sys

import numpy as np
import pandas as pd

path = pathlib.Path(__file__).with_name("after.py")
space = {"__file__": str(path), "__name__": "after"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(path.read_text().split('d = closeness(["nclicks"])')[0], str(path), "exec"), space)
a, info, clans, F, test = (space[k] for k in ("a", "info", "clans", "F", "test"))


def distances(by):
    """For every call: distance to the own center without its stay, and mean distance to the centers of other clans."""
    s, n = a.groupby(["clan_name", by])[F].sum(), a.groupby(["clan_name", by]).size()
    own, rest = pd.Series(np.nan, a.index), pd.Series(np.nan, a.index)
    for (clan, key, ep), q in a.groupby(["clan_name", by, "ep"]):
        left = n[clan, key] - len(q)
        if left >= 10:
            own[q.index] = np.linalg.norm(q[F].values - (s.loc[(clan, key)].values - q[F].sum().values) / left, axis=1)
        far = [np.linalg.norm(q[F].values - s.loc[(c, key)].values / n[c, key], axis=1) for c in clans if c != clan and n.get((c, key), 0) >= 10]
        if far:
            rest[q.index] = np.mean(far, 0)
    return own, rest


def stays(v):
    return v.dropna().groupby([a.ep, a.t]).mean().groupby("ep").mean().reindex(info.index)


kind, count = distances("coda_type"), distances("nclicks")
both = kind[0].notna() & kind[1].notna()
print(f"calls {len(a)}: own distance with the type held {kind[0].notna().sum()}, to another clan {kind[1].notna().sum()}, both {both.sum()}")
print("type held, calls with both distances       ", test(stays((kind[1] - kind[0])[both]), k=10000))
print("number of clicks held, on the same calls   ", test(stays((count[1] - count[0])[both]), k=10000))
print("number of clicks held, all calls with both ", test(stays(count[1] - count[0]), k=10000))
