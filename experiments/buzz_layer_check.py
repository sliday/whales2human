"""Independent T-163 audit. pyreadr drops R row names, so map contiguous
within-tag positions back to the first R row name of each deployment."""

import argparse
import hashlib
import io
from pathlib import Path

import numpy as np
import pandas as pd
import pyreadr

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("source", type=Path)
parser.add_argument("details", type=Path)
args = parser.parse_args()
path = args.source
sha = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
    raise ValueError("Wrong archive version")
data = pyreadr.read_r(str(path))
m = data["mtab"]
m["ok"] = data["fitBool_baseline"].iloc[:, 0]
m["clock"] = m.datetime.dt.round("100ms").dt.as_unit("ns").astype("int64") // 100_000_000
first = {
    "241a": 27485,
    "241b": 28892,
    "244a": 31401,
    "245a": 33477,
    "255b": 41681,
    "255c": 42741,
    "259a": 43495,
    "259b": 43859,
}
times = {}
for tag, start in first.items():
    q = m[m.ind == "sw19_" + tag]
    assert (np.diff(q.clock) == 600).all()
    times[tag] = {v.clock: (v, n) for n, v in enumerate(q.itertuples(), start)}


def window(tag, t):
    if not all(s in tag and tag[s][0].ok for s in range(t - 3000, t + 601, 600)):
        return
    a, b, c, d, e, f, g = [tag[s][0] for s in range(t - 3000, t + 601, 600)]
    z = [v.depth_first for v in (a, b, c, d, e, f, g)]
    past = (a, b, c, d, e)
    h = [
        z[5],
        z[5] - z[4],
        z[4] - z[3],
        z[3] - z[2],
        z[2] - z[1],
        z[1] - z[0],
        abs(z[5] - z[4]),
        z[5] - z[2],
        e.fluken,
        e.BUZZ_pres,
        sum(v.fluken for v in past) / 5,
        sum(v.BUZZ_pres for v in past) / 5,
        e.TS,
        e.DW_2h,
        e.UPAS_2h,
    ]
    return h, z[6] - z[5], f, tag[t][1]


def rebuild(shift):
    found = []
    pairs = {1: ("241a", "241b"), 3: ("244a", "245a"), 8: ("255b", "255c"), 9: ("259a", "259b")}
    for g, (one, two) in pairs.items():
        for a, b in [(one, two), (two, one)]:
            # Walk forward from A to the first compatible B start, in tenths of seconds.
            for t in times[a]:
                u = t + 1200 - shift * 600
                target = u + (next(iter(times[b])) - u) % 600
                wa, wb = window(times[a], t), window(times[b], target)
                if not wa or not wb:
                    continue
                ah, da, donor, j = wa
                h, dy, _, i = wb
                layer = ah[0] + da / 2
                diff = layer - h[0]
                x = h + ah + [donor.fluken, da, diff, abs(diff), np.sign(diff)]
                cue = donor.BUZZ_pres
                if (
                    min(layer, h[0]) < 100
                    or abs(diff) < 50
                    or not np.isfinite(x + [dy, cue]).all()
                ):
                    continue
                found.append((i, j, g, b, x, dy, cue, (target - t - 600) / 10))
    return pd.DataFrame(
        found, columns=["i", "j", "group", "b", "x", "y", "cue", "gap"]
    ).sort_values("i")


def solve(x, y, test):
    # Least squares on an augmented system, with an explicit intercept.
    sd = x[~test].std(0)
    scaled = (x - x[~test].mean(0)) / np.where(sd > 0, sd, 1)
    design = np.column_stack([np.ones(len(x)), scaled])
    k = x.shape[1]
    penalty = np.column_stack([np.zeros(k), np.sqrt(30) * np.eye(k)])
    beta = np.linalg.lstsq(
        np.vstack([design[~test], penalty]),
        np.vstack([y[~test], np.zeros((k, y.shape[1]))]),
        rcond=None,
    )[0]
    return design[test] @ beta


def score(rows):
    r = rows.copy()
    x = np.stack(r.x)
    y = r[["y", "cue"]].to_numpy()
    for g in r.group.unique():
        held = r.group.to_numpy() == g
        r.loc[held, ["C", "p"]] = solve(x, y, held)
        r.loc[held, "H"] = solve(x[:, :15], y[:, :1], held).ravel()
    r["p"] = np.clip(r.p, 0, 1)
    r["F"] = r.C + 5 * x[:, -1] * (r.cue - r.p)
    r["saved"] = (r.y - r.C) ** 2 - (r.y - r.F) ** 2
    loss = r[["C", "F", "H"]].sub(r.y, axis=0).pow(2).groupby(r.b).mean().mean()
    print(len(r), r.cue.sum(), loss.round(8).to_dict())
    return r


rows = rebuild(0)
verified = score(rows)
raw = args.details.read_text(encoding="utf-8-sig")
main = pd.read_csv(io.StringIO(raw[raw.index("group,b,i,") :])).sort_values("i")
for col in ("i", "j", "group", "b", "cue"):
    assert np.array_equal(verified[col].to_numpy(), main[col].to_numpy()), col
for col in ("gap", "y", "C", "p", "H", "F", "saved"):
    error = max(abs(main[col].to_numpy() - verified[col].to_numpy()))
    assert error < 1e-7, (col, error)
    print(col, error)
print("All primary matches and forecasts verified")
for g in [1, 3, 8, 9]:
    score(rows[rows.group != g])
for shift in [-1, 1]:
    score(rebuild(shift))
